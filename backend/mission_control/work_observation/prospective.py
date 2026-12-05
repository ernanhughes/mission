"""Evidence-backed prospective Work Outcome provisioning.

This creates prospective episode, objective, imported finding, and pending
proposal records in the existing Work Outcome tables. It does not reconstruct
activity, approve a proposal, create an envelope, reserve funds, or execute
work.
"""

from __future__ import annotations

import hashlib
import json
import re
import uuid
from typing import Any

from mission_control import models as orm
from mission_control.persistence.db import Database, now_iso
from mission_control.work_observation.proposals import scope_hash_of

_IDEMPOTENCY_KEY = re.compile(r"^[A-Za-z0-9._:-]{1,120}$")
_SHA256 = re.compile(r"^[a-f0-9]{64}$")
_AUTH_REF = re.compile(r"^doc[0-9]{2}@sha256:[a-f0-9]{64}$")
_SCHEMA = "mission.work-prospective.v1"


class ProspectiveWorkService:
    """Prepare human-directed work using existing Work Outcome records."""

    def __init__(self, database: Database) -> None:
        self._database = database

    def provision(self, payload: dict[str, Any]) -> dict[str, Any]:
        normalized, error = self._validate(payload)
        if error:
            return {"status": "rejected", "error": error}

        canonical = json.dumps(
            normalized, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        )
        if len(canonical.encode("utf-8")) > 32 * 1024:
            return {"status": "rejected", "error": "prospective work payload exceeds 32 KiB"}
        source_digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        identity = hashlib.sha256(
            normalized["idempotency_key"].encode("utf-8")
        ).hexdigest()[:24]
        episode_id = f"ep:prospective:{identity}"
        objective_id = f"obj:prospective:{identity}"
        finding_id = f"wf:imported:{identity}"
        proposal_id = f"wp:prospective:{identity}"

        with self._database.session() as session:
            if session.get(orm.Project, normalized["project_key"]) is None:
                return {"status": "rejected", "error": "project is not registered"}
            existing = session.get(orm.WoEpisode, episode_id)
            if existing is not None:
                if existing.kind != "prospective" or existing.source_digest != source_digest:
                    return {"status": "conflict", "error": "idempotency key already binds different prospective work"}
                objective = session.get(orm.WoObjective, objective_id)
                finding = session.get(orm.WoFinding, finding_id)
                proposal = session.get(orm.WoProposal, proposal_id)
                if (objective is None or finding is None or proposal is None
                        or proposal.episode_id != episode_id
                        or proposal.project_key != normalized["project_key"]):
                    return {"status": "conflict", "error": "existing prospective records are incomplete or inconsistent"}
                return self._result(
                    "duplicate", episode_id, objective_id, finding_id,
                    proposal_id, source_digest, proposal.status,
                )

            if any(session.get(model, ident) is not None for model, ident in (
                (orm.WoObjective, objective_id), (orm.WoFinding, finding_id),
                (orm.WoProposal, proposal_id),
            )):
                return {"status": "conflict", "error": "prospective identity collides with an existing Work Outcome record"}

            now = now_iso()
            session.add(orm.WoEpisode(
                id=episode_id,
                project_key=normalized["project_key"],
                title=normalized["title"],
                kind="prospective",
                status="candidate",
                parent_id=None,
                # Prospective work has no observed activity timestamps.
                first_seen_ms=0,
                last_seen_ms=0,
                source_digest=source_digest,
                version=1,
                created_at=now,
                updated_at=now,
            ))
            session.add(orm.WoObjective(
                id=objective_id,
                episode_id=episode_id,
                text=normalized["objective"]["text"],
                authority="explicit_user",
                status="current",
                version=1,
                source_digest=source_digest,
                extractor="prospective-owner-intent.v1",
                observed_at=now,
                created_at=now,
            ))

            finding = normalized["finding"]
            evidence_refs = self._evidence_refs(normalized)
            session.add(orm.WoFinding(
                id=finding_id,
                episode_id=episode_id,
                requirement_id=None,
                kind="imported_editorial_evidence",
                severity="moderate",
                status="suspected",
                title=f"Imported Writer finding: {finding['code']}",
                rationale=finding["summary"],
                evidence_refs=evidence_refs,
                next_action="Use this source-bound Writer finding in the pending human-directed investigation.",
                closure_evidence="",
                observed_at=now,
                created_at=now,
            ))

            proposal = normalized["proposal"]
            proposal_scope = json.dumps(
                proposal["scope"], ensure_ascii=False, sort_keys=True,
                separators=(",", ":"),
            )
            exclusions = proposal["exclusions"]
            acceptance_criteria = proposal["acceptance_criteria"]
            category = "REQUEST_USER_DECISION"
            session.add(orm.WoProposal(
                id=proposal_id,
                episode_id=episode_id,
                group_id=None,
                project_key=normalized["project_key"],
                action_category=category,
                objective=normalized["objective"]["text"],
                scope=proposal_scope,
                exclusions=exclusions,
                acceptance_criteria=acceptance_criteria,
                required_verification=proposal["required_verification"],
                suggested_route=proposal["suggested_route"],
                cost_constraints=proposal["cost_constraints"],
                risk="moderate",
                status="draft",
                version=1,
                scope_hash=scope_hash_of(
                    category, proposal_scope, exclusions,
                    acceptance_criteria, 1,
                ),
                closure_status="open",
                observed_at=now,
                created_at=now,
            ))
            session.add(orm.WoProposalFinding(
                proposal_id=proposal_id, finding_id=finding_id,
            ))
            session.add(orm.WoProposalEvent(
                id=uuid.uuid4().hex[:16],
                proposal_id=proposal_id,
                from_status="",
                to_status="draft",
                actor="system",
                reason="prospective work prepared; no owner approval recorded",
                created_at=now,
            ))

            source_refs = [*normalized["authorization_refs"],
                           *self._finding_refs(finding)]
            seen: set[str] = set()
            for item in source_refs:
                ref = item["ref"]
                if ref in seen:
                    continue
                seen.add(ref)
                assoc_id = hashlib.sha1(
                    f"{episode_id}|{item['kind']}|{ref}|explicit".encode("utf-8")
                ).hexdigest()[:24]
                session.add(orm.WoEpisodeAssociation(
                    id=assoc_id,
                    episode_id=episode_id,
                    assoc_type=item["kind"][:32],
                    target_ref=ref[:500],
                    method="explicit",
                    confidence="explicit",
                    reason="source recorded for prospective human-directed work; not reconstructed activity",
                    signals=[source_digest],
                    recon_version=0,
                    valid=1,
                    created_at=now,
                ))

        return self._result(
            "created", episode_id, objective_id, finding_id,
            proposal_id, source_digest, "draft",
        )

    @staticmethod
    def _result(status: str, episode_id: str, objective_id: str,
                finding_id: str, proposal_id: str, source_digest: str,
                proposal_status: str) -> dict[str, Any]:
        return {
            "status": status,
            "episode_id": episode_id,
            "objective_id": objective_id,
            "finding_id": finding_id,
            "proposal_id": proposal_id,
            "source_digest": source_digest,
            "proposal_status": proposal_status,
            "owner_approval_recorded": False,
            "work_envelope_created": False,
            "reservations_created": False,
            "model_calls": 0,
        }

    @staticmethod
    def _finding_refs(finding: dict[str, Any]) -> list[dict[str, str]]:
        report_ref = (
            f"writer-report:{finding['report_id']}"
            f"@sha256:{finding['report_sha256']}"
        )
        chapter_ref = (
            f"source:{finding['chapter_id']}"
            f"@sha256:{finding['source_sha256']}"
            f"#L{finding['start_line']}-L{finding['end_line']}"
        )
        return [
            {"kind": "writer_finding", "ref": f"writer-finding:{finding['external_id']}"},
            {"kind": "writer_report", "ref": report_ref},
            {"kind": "source", "ref": chapter_ref},
        ]

    @classmethod
    def _evidence_refs(cls, payload: dict[str, Any]) -> list[str]:
        refs = [item["ref"] for item in payload["authorization_refs"]]
        refs.extend(item["ref"] for item in cls._finding_refs(payload["finding"]))
        refs.append(
            f"writer-report-fingerprint:{payload['finding']['report_fingerprint']}"
        )
        return refs

    @staticmethod
    def _validate(payload: Any) -> tuple[dict[str, Any], str]:
        if not isinstance(payload, dict) or payload.get("schema_version") != _SCHEMA:
            return {}, f"schema_version must be {_SCHEMA}"
        try:
            key = str(payload["idempotency_key"]).strip()
            project_key = str(payload["project_key"]).strip()
            title = str(payload["title"]).strip()
            objective = payload["objective"]
            finding = payload["finding"]
            proposal = payload["proposal"]
            auth_refs = payload["authorization_refs"]
        except (KeyError, TypeError):
            return {}, "required prospective work fields are missing"
        if not _IDEMPOTENCY_KEY.fullmatch(key):
            return {}, "idempotency_key must use letters, digits, dot, underscore, colon or hyphen"
        if not project_key or len(project_key) > 200 or not title or len(title) > 500:
            return {}, "project_key or title is invalid"
        if not isinstance(objective, dict) or not isinstance(finding, dict) or not isinstance(proposal, dict):
            return {}, "objective, finding and proposal must be objects"
        objective_text = str(objective.get("text") or "").strip()
        if not objective_text or len(objective_text) > 2000:
            return {}, "objective.text is required and must be at most 2000 characters"
        if objective.get("authority") != "explicit_user":
            return {}, "prospective objective authority must be explicit_user"
        if not isinstance(auth_refs, list) or not 1 <= len(auth_refs) <= 16:
            return {}, "one to sixteen authorization_refs are required"
        normalized_refs = []
        for item in auth_refs:
            if not isinstance(item, dict):
                return {}, "authorization_refs entries must be objects"
            kind = str(item.get("kind") or "").strip()
            ref = str(item.get("ref") or "").strip()
            if not kind or not ref or len(kind) > 32 or len(ref) > 500:
                return {}, "authorization reference kind/ref is invalid"
            if kind == "owner_authorization" and not _AUTH_REF.fullmatch(ref):
                return {}, "owner authorization refs must bind a numbered source document by SHA-256"
            normalized_refs.append({"kind": kind, "ref": ref})
        if not any(item["kind"] == "owner_authorization" for item in normalized_refs):
            return {}, "an owner_authorization source is required"

        required_finding = (
            "external_id", "code", "summary", "chapter_id", "report_id",
            "report_sha256", "report_fingerprint", "source_sha256",
        )
        clean_finding = {key: str(finding.get(key) or "").strip()
                         for key in required_finding}
        if any(not clean_finding[key] for key in required_finding):
            return {}, "finding identity, source, report and summary are required"
        for key in ("report_sha256", "report_fingerprint", "source_sha256"):
            if not _SHA256.fullmatch(clean_finding[key]):
                return {}, f"finding.{key} must be a lowercase SHA-256 digest"
        try:
            start_line, end_line = int(finding["start_line"]), int(finding["end_line"])
        except (KeyError, TypeError, ValueError):
            return {}, "finding line range is required"
        if start_line < 1 or end_line < start_line or end_line > 100_000:
            return {}, "finding line range is invalid"
        clean_finding.update({"start_line": start_line, "end_line": end_line})

        if not isinstance(proposal.get("scope"), dict):
            return {}, "proposal.scope must be an object"
        if not all(str(proposal.get(key) or "").strip() for key in (
            "exclusions", "acceptance_criteria", "required_verification",
            "suggested_route", "cost_constraints",
        )):
            return {}, "proposal exclusions, criteria, verification, route and cost limits are required"
        scope = proposal["scope"]
        # This commission has one exact candidate. Bind the imported finding
        # and approval payload to its canonical R1 scope, rather than accepting
        # a caller-created scope that only names the same schema.
        from mission_control.harness_book_purpose import CANDIDATE_BINDINGS
        from mission_control.harness_cultivation import cultivation_envelope_scope

        candidate_id = scope.get("candidate_id")
        if candidate_id != "candidate-17-durable-journal":
            return {}, "proposal scope must select the approved Chapter 17 candidate"
        binding = CANDIDATE_BINDINGS[candidate_id]
        try:
            canonical_scope = json.loads(cultivation_envelope_scope(
                candidate_id=candidate_id,
                purpose_revision=str(scope.get("purpose_revision") or ""),
            ))
        except (RuntimeError, TypeError, ValueError, json.JSONDecodeError):
            return {}, "the approved candidate purpose scope is unavailable"
        if scope != canonical_scope:
            return {}, "proposal.scope must exactly match the canonical candidate-only R1 scope"
        expected_finding = {
            "external_id": binding["finding_id"],
            "chapter_id": binding["chapter_id"],
            "report_id": binding["report_id"],
            "report_sha256": binding["report_sha256"],
            "report_fingerprint": binding["report_fingerprint"],
            "source_sha256": binding["source_sha256"],
            "start_line": binding["start_line"],
            "end_line": binding["end_line"],
            "code": "READABILITY.LONG_SENTENCE",
        }
        if any(clean_finding.get(key) != value
               for key, value in expected_finding.items()):
            return {}, "imported finding does not match the approved Writer evidence binding"
        if objective_text != binding["educational_objective"]:
            return {}, "objective does not match the approved candidate objective"

        return {
            "schema_version": _SCHEMA,
            "idempotency_key": key,
            "project_key": project_key,
            "title": title,
            "objective": {"text": objective_text, "authority": "explicit_user"},
            "authorization_refs": normalized_refs,
            "finding": {**clean_finding, "kind": str(finding.get("kind") or "imported_editorial_evidence")[:64]},
            "proposal": {
                "scope": scope,
                "exclusions": str(proposal["exclusions"]).strip()[:2000],
                "acceptance_criteria": str(proposal["acceptance_criteria"]).strip()[:2000],
                "required_verification": str(proposal["required_verification"]).strip()[:2000],
                "suggested_route": str(proposal["suggested_route"]).strip()[:80],
                "cost_constraints": str(proposal["cost_constraints"]).strip()[:500],
            },
        }, ""
