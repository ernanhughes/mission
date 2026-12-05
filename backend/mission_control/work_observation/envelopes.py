"""WORK-OUTCOME-01 W8: prospective Work Envelope registration + linkage.

An envelope binds pre-authorized intent (objective + requirement
versions + authorization ref + acceptance policy) to a work identity
BEFORE execution. It is metadata (~700 bytes), never model context:
no conversation history, no evidence packets travel with it.

References are validated, not invented: episode/objective/requirement/
finding/proposal ids must resolve; repositories must be known
GitRepository uids; commit SHAs must resolve to linked episode commits
or existing repo objects; sessions to OpenCode sessions; test receipts
to AITest receipts; reviews to GitReview rows. Unknown refs are
rejected. Execution links carry the envelope id (real parentage, not
an anecdote table).
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import uuid
from datetime import datetime, timezone
from typing import Any

from mission_control import models as orm
from mission_control.persistence.db import Database, now_iso

SCHEMA = "work-envelope.v1"
HARNESS_BUDGET_SETTING_KEY = "harness.cultivation.budget.v1"
_HARNESS_APPROVED_PROPOSAL_STATES = ("approved", "queued")
HARNESS_OUTCOME_SETTING_KEY = "harness.cultivation.outcomes.v1"


def _jl(value: Any) -> list:
    """JSON columns over TEXT DDL come back as strings on PostgreSQL
    (SQLite deserializes them). Normalize to lists at every read so
    PG and SQLite behave identically. Never silently invent content:
    unparseable values become []."""
    if isinstance(value, list):
        return value
    if isinstance(value, str):
        try:
            parsed = json.loads(value)
            return parsed if isinstance(parsed, list) else []
        except (ValueError, TypeError):
            return []
    return []


def _harness_imported_finding_id(session: Any, proposal: Any,
                                 scope: dict[str, Any]) -> str | None:
    """Resolve the imported Work Outcome finding bound to a Writer finding.

    HARNESS proposal scope keeps Writer's stable external finding ID. The
    Work Outcome store gives imported findings their own `wf:imported:` ID;
    the evidence references are the source-bound bridge between those IDs.
    """
    from mission_control.harness_book_purpose import CANDIDATE_BINDINGS

    candidate_id = scope.get("candidate_id")
    binding = CANDIDATE_BINDINGS.get(candidate_id)
    if not isinstance(binding, dict) or scope.get("finding_id") != binding.get("finding_id"):
        return None
    expected_refs = {
        f"writer-finding:{binding['finding_id']}",
        f"writer-report:{binding['report_id']}@sha256:{binding['report_sha256']}",
        (f"source:{binding['chapter_id']}@sha256:{binding['source_sha256']}"
         f"#L{binding['start_line']}-L{binding['end_line']}"),
        f"writer-report-fingerprint:{binding['report_fingerprint']}",
    }
    links = session.query(orm.WoProposalFinding).filter_by(
        proposal_id=proposal.id).all()
    matches = []
    for link in links:
        finding = session.get(orm.WoFinding, link.finding_id)
        if (finding is not None and finding.episode_id == proposal.episode_id
                and expected_refs.issubset(set(_jl(finding.evidence_refs)))):
            matches.append(finding.id)
    return matches[0] if len(matches) == 1 else None

LINK_STATUSES = {"handed_off", "running", "reported_complete",
                 "verification_pending", "verified_resolved", "failed"}


def commission_digest_of(objective_text: str, requirements: list[dict],
                         scope: str, acceptance: str,
                         authorization_ref: str = "",
                         repositories: list | None = None,
                         acceptance_policy_ref: str = "") -> str:
    canon = json.dumps({"objective": objective_text,
                        "requirements": requirements,
                        "scope": scope,
                        "acceptance": acceptance,
                        "authorization_ref": authorization_ref,
                        "repositories": sorted(repositories or []),
                        "acceptance_policy_ref": acceptance_policy_ref},
                       sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canon.encode()).hexdigest()[:32]


class EnvelopeService:
    def __init__(self, database: Database,
                 opencode_db_path: Any | None = None) -> None:
        from pathlib import Path

        self._database = database
        self._opencode_db_path = Path(opencode_db_path) \
            if opencode_db_path else None

    def record_harness_cultivation_outcome(self, *, project_id: str,
                                          objective_id: str,
                                          execution_id: str,
                                          outcome: dict[str, Any]) -> dict[str, Any]:
        """Persist one bounded R1 outcome under its exact project/objective.

        This is a HARNESS-specific extension to Work Outcome's existing
        Setting store, not a general memory service. Evidence references and
        author-decision state are retained; manuscript text is never stored.
        """
        if (project_id != "harness" or not re.fullmatch(r"[A-Za-z0-9._:-]{1,160}", objective_id)
                or not re.fullmatch(r"[A-Za-z0-9._:-]{1,160}", execution_id)
                or not isinstance(outcome, dict)):
            return {"status": "rejected", "error": "HARNESS outcome identity is invalid"}
        if (outcome.get("project_id") != project_id
                or outcome.get("objective_id") != objective_id
                or outcome.get("execution_id") != execution_id
                or outcome.get("author_decision") != "pending"
                or outcome.get("canonical_source_mutation") is not False):
            return {"status": "rejected", "error": "HARNESS outcome does not preserve its exact scope and decision boundary"}
        payload = json.dumps(outcome, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        if len(payload.encode("utf-8")) > 64 * 1024:
            return {"status": "rejected", "error": "HARNESS outcome exceeds the 64 KiB artifact bound"}
        digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        key = f"{HARNESS_OUTCOME_SETTING_KEY}:{project_id}:{objective_id}"
        with self._database.session() as session:
            row = session.query(orm.Setting).filter_by(key=key).with_for_update().first()
            value = row.value if row is not None else {
                "schema_version": "harness.cultivation-outcomes.v1",
                "project_id": project_id, "objective_id": objective_id,
                "records": [],
            }
            if (not isinstance(value, dict)
                    or value.get("schema_version") != "harness.cultivation-outcomes.v1"
                    or value.get("project_id") != project_id
                    or value.get("objective_id") != objective_id
                    or not isinstance(value.get("records"), list)):
                return {"status": "rejected", "error": "stored HARNESS outcome record is malformed"}
            records = value["records"]
            existing = next((item for item in records
                             if isinstance(item, dict) and item.get("execution_id") == execution_id), None)
            if existing is not None:
                same = existing.get("outcome_sha256") == digest
                return {"status": "duplicate" if same else "conflict",
                        "outcome_sha256": digest if same else None}
            if len(records) >= 20:
                return {"status": "rejected", "error": "HARNESS objective outcome history reached its 20-record bound"}
            records = [*records, {"execution_id": execution_id,
                                  "recorded_at": now_iso(),
                                  "outcome_sha256": digest,
                                  "outcome": outcome}]
            updated = {**value, "records": records}
            if row is None:
                session.add(orm.Setting(key=key, value=updated, updated_at=now_iso()))
            else:
                row.value = updated
                row.updated_at = now_iso()
        return {"status": "recorded", "outcome_sha256": digest,
                "project_id": project_id, "objective_id": objective_id,
                "execution_id": execution_id}

    def get_harness_cultivation_outcomes(self, *, project_id: str,
                                         objective_id: str) -> dict[str, Any]:
        """Read only the exact objective-scoped HARNESS outcome history."""
        if project_id != "harness" or not re.fullmatch(r"[A-Za-z0-9._:-]{1,160}", objective_id):
            return {"status": "rejected", "records": []}
        key = f"{HARNESS_OUTCOME_SETTING_KEY}:{project_id}:{objective_id}"
        with self._database.session() as session:
            row = session.query(orm.Setting).filter_by(key=key).first()
            value = row.value if row is not None else None
        if value is None:
            return {"status": "empty", "project_id": project_id,
                    "objective_id": objective_id, "records": []}
        if (not isinstance(value, dict)
                or value.get("schema_version") != "harness.cultivation-outcomes.v1"
                or value.get("project_id") != project_id
                or value.get("objective_id") != objective_id
                or not isinstance(value.get("records"), list)):
            return {"status": "unavailable", "records": []}
        verified = []
        for item in value["records"]:
            if not isinstance(item, dict) or not isinstance(item.get("outcome"), dict):
                return {"status": "unavailable", "records": []}
            canon = json.dumps(item["outcome"], ensure_ascii=False, sort_keys=True, separators=(",", ":"))
            if (item.get("outcome").get("project_id") != project_id
                    or item.get("outcome").get("objective_id") != objective_id
                    or item.get("execution_id") != item.get("outcome").get("execution_id")
                    or hashlib.sha256(canon.encode("utf-8")).hexdigest() != item.get("outcome_sha256")):
                return {"status": "unavailable", "records": []}
            verified.append(item)
        return {"status": "available", "project_id": project_id,
                "objective_id": objective_id, "records": verified}

    def get_harness_cultivation_route_qualification(self) -> dict[str, Any] | None:
        """Return the persisted passage-free route qualification, if present."""
        key = "harness.cultivation.route-qualification.v1"
        with self._database.session() as session:
            row = session.query(orm.Setting).filter_by(key=key).first()
            value = row.value if row is not None else None
        if (not isinstance(value, dict)
                or value.get("schema_version") != "harness.cultivation-route-qualification.v1"
                or value.get("routes") != {
                    "default_deepseek_go": "passed", "default_luna_go": "passed"}):
            return None
        return value

    def get_harness_cultivation_envelope_binding(
            self, *, envelope_id: str, candidate_id: str,
            purpose_revision: str) -> dict[str, Any] | None:
        """Resolve the approved exact criteria and imported finding for R1."""
        from mission_control.harness_cultivation import cultivation_envelope_scope
        from mission_control.work_observation.proposals import scope_hash_of

        try:
            exact_scope = cultivation_envelope_scope(
                candidate_id=candidate_id, purpose_revision=purpose_revision)
        except (TypeError, ValueError):
            return None
        with self._database.session() as session:
            envelope = session.query(orm.WoWorkEnvelope).filter_by(
                id=envelope_id).first()
            if (envelope is None or envelope.status != "active"
                    or not isinstance(envelope.authorization_ref, str)
                    or not envelope.authorization_ref.startswith("proposal:")):
                return None
            proposal_id = envelope.authorization_ref.split(":", 1)[1].split("@", 1)[0]
            proposal = session.query(orm.WoProposal).filter_by(id=proposal_id).first()
            if (proposal is None
                    or proposal.status not in _HARNESS_APPROVED_PROPOSAL_STATES
                    or proposal.project_key != "harness"
                    or proposal.action_category != "REQUEST_USER_DECISION"
                    or proposal.scope != exact_scope
                    or proposal.scope_hash != scope_hash_of(
                        proposal.action_category, proposal.scope,
                        proposal.exclusions, proposal.acceptance_criteria,
                        proposal.version)):
                return None
            events = session.query(orm.WoProposalEvent).filter_by(
                proposal_id=proposal.id, to_status="approved").all()
            scope = json.loads(proposal.scope)
            finding_id = _harness_imported_finding_id(session, proposal, scope)
            if (finding_id is None
                    or envelope.authorization_ref !=
                    f"proposal:{proposal.id}@v{proposal.version}:{proposal.scope_hash}"
                    or envelope.originating_findings != [finding_id]
                    or not any(event.actor.strip().lower() not in {"", "system", "model"}
                               for event in events)):
                return None
            return {"proposal_id": proposal.id,
                    "acceptance_criteria": proposal.acceptance_criteria,
                    "originating_finding_id": finding_id}

    def get_harness_cultivation_operational_state(self) -> dict[str, Any]:
        """Expose read-only Work Outcome prerequisites for Mission's gate UI."""
        approval_found = False
        envelope_found = False
        reservation_plan_found = False
        with self._database.session() as session:
            proposals = session.query(orm.WoProposal).filter(
                orm.WoProposal.project_key == "harness",
                orm.WoProposal.status.in_(_HARNESS_APPROVED_PROPOSAL_STATES),
                orm.WoProposal.action_category == "REQUEST_USER_DECISION").all()
            for proposal in proposals:
                try:
                    scope = json.loads(proposal.scope)
                except (TypeError, json.JSONDecodeError):
                    continue
                if scope.get("schema") != "mission.harness-cultivation-scope.v1":
                    continue
                from mission_control.work_observation.proposals import scope_hash_of
                from mission_control.harness_cultivation import cultivation_envelope_scope
                if proposal.scope_hash != scope_hash_of(
                        proposal.action_category, proposal.scope,
                        proposal.exclusions, proposal.acceptance_criteria,
                        proposal.version):
                    continue
                try:
                    exact_scope = cultivation_envelope_scope(
                        candidate_id=scope.get("candidate_id"),
                        purpose_revision=scope.get("purpose_revision"))
                except (TypeError, ValueError):
                    continue
                if proposal.scope != exact_scope:
                    continue
                events = session.query(orm.WoProposalEvent).filter_by(
                    proposal_id=proposal.id, to_status="approved").all()
                human_approved = any(
                    event.actor.strip().lower() not in {"", "system", "model"}
                    for event in events)
                if not human_approved:
                    continue
                approval_found = True
                authority_ref = f"proposal:{proposal.id}@v{proposal.version}:{proposal.scope_hash}"
                envelopes = session.query(orm.WoWorkEnvelope).filter_by(
                    episode_id=proposal.episode_id, status="active",
                    authorization_ref=authority_ref,
                    programme_id="HARNESS-EVOLUTION-01", stage_id="HARNESS-02B",
                ).all()
                imported_finding_id = _harness_imported_finding_id(
                    session, proposal, scope)
                if (imported_finding_id is None or not any(
                        envelope.originating_findings == [imported_finding_id]
                        and envelope.acceptance_policy_ref == "harness-candidate-only.v1"
                        for envelope in envelopes)):
                    continue
                envelope_found = True
                row = session.query(orm.Setting).filter_by(
                    key=f"{HARNESS_BUDGET_SETTING_KEY}:{proposal.id}").first()
                budget = row.value if row is not None else None
                reservations = budget.get("reservations") if isinstance(budget, dict) else None
                items = list(reservations.values()) if isinstance(reservations, dict) else []
                amounts = [item.get("reserved_usd") for item in items
                           if isinstance(item, dict)]
                valid_amounts = (len(amounts) == 6 and all(
                    not isinstance(amount, bool) and isinstance(amount, (int, float))
                    and math.isfinite(amount) and amount == 0.5 for amount in amounts))
                if (len(items) == 6 and all(isinstance(item, dict) for item in items)
                        and valid_amounts and sum(amounts) == 3.0
                        and sum(item.get("operation_kind") == "route_probe" for item in items) == 2
                        and sum(item.get("operation_kind") == "generation" for item in items) == 1
                        and sum(item.get("operation_kind") == "evaluation" for item in items) == 3):
                    reservation_plan_found = True
        qualification = self.get_harness_cultivation_route_qualification()
        return {
            "owner_approval_recorded": approval_found,
            "active_work_envelope_recorded": envelope_found,
            "six_operation_reservation_plan_recorded": reservation_plan_found,
            "route_qualification_recorded": qualification is not None,
        }

    def get_harness_cultivation_probe_plan(
            self, *, proposal_id: str, envelope_id: str,
            allow_spent: bool = False) -> dict[str, Any]:
        """Return only the two unspent route-probe grants under owner approval."""
        with self._database.session() as session:
            proposal = session.query(orm.WoProposal).filter_by(id=proposal_id).first()
            envelope = session.query(orm.WoWorkEnvelope).filter_by(id=envelope_id).first()
            if (proposal is None or envelope is None
                    or proposal.status not in _HARNESS_APPROVED_PROPOSAL_STATES
                    or proposal.project_key != "harness"
                    or proposal.action_category != "REQUEST_USER_DECISION"
                    or envelope.status != "active"
                    or envelope.authorization_ref != f"proposal:{proposal.id}@v{proposal.version}:{proposal.scope_hash}"):
                return {"status": "rejected", "reason": "approved proposal and active envelope are required"}
            events = session.query(orm.WoProposalEvent).filter_by(
                proposal_id=proposal_id, to_status="approved").all()
            if not any(event.actor.strip().lower() not in {"", "system", "model"}
                       for event in events):
                return {"status": "rejected", "reason": "human approval event is missing"}
            from mission_control.work_observation.proposals import scope_hash_of
            if proposal.scope_hash != scope_hash_of(
                    proposal.action_category, proposal.scope,
                    proposal.exclusions, proposal.acceptance_criteria,
                    proposal.version):
                return {"status": "rejected", "reason": "approved proposal scope hash is stale"}
            try:
                scope = json.loads(proposal.scope)
            except (TypeError, json.JSONDecodeError):
                return {"status": "rejected", "reason": "approved HARNESS scope is invalid"}
            from mission_control.harness_cultivation import cultivation_envelope_scope
            try:
                exact_scope = cultivation_envelope_scope(
                    candidate_id=scope.get("candidate_id"),
                    purpose_revision=scope.get("purpose_revision"))
            except (TypeError, ValueError):
                return {"status": "rejected", "reason": "approved HARNESS scope is outside the fixed candidate-only boundary"}
            imported_finding_id = _harness_imported_finding_id(
                session, proposal, scope)
            if (proposal.scope != exact_scope or imported_finding_id is None
                    or envelope.originating_findings != [imported_finding_id]
                    or envelope.acceptance_policy_ref != "harness-candidate-only.v1"
                    or envelope.programme_id != "HARNESS-EVOLUTION-01"
                    or envelope.stage_id != "HARNESS-02B"):
                return {"status": "rejected", "reason": "active envelope does not bind the exact approved candidate and imported finding"}
            row = session.query(orm.Setting).filter_by(
                key=f"{HARNESS_BUDGET_SETTING_KEY}:{proposal_id}").first()
            budget = row.value if row is not None else None
            reservations = budget.get("reservations") if isinstance(budget, dict) else None
            if (not isinstance(reservations, dict)
                    or budget.get("schema_version") != "harness.cultivation-budget.v1"):
                return {"status": "unavailable", "reason": "approved reservation plan is missing"}
            probes = {route: [(ident, item) for ident, item in reservations.items()
                              if isinstance(item, dict)
                              and item.get("operation_kind") in {"route_probe", "route_probe_successor"}
                              and item.get("route") == route
                              and item.get("state") != "released"]
                      for route in ("default_deepseek_go", "default_luna_go")}
            if any(len(items) != 1 for items in probes.values()):
                return {"status": "unavailable", "reason": "exactly one reserved probe per approved route is required"}
            result = {}
            for route, items in probes.items():
                reservation_id, item = items[0]
                allowed_states = {"reserved", "claimed", "settled"} if allow_spent else {"reserved"}
                if item.get("state") not in allowed_states or item.get("revoked") is not False:
                    return {"status": "unavailable", "reason": "a route-probe reservation is spent or revoked"}
                result[route] = {"reservation_id": reservation_id, **item}
        return {"status": "available", "proposal_id": proposal_id,
                "envelope_id": envelope_id, "probes": result}

    def record_harness_cultivation_route_qualification(
            self, *, proposal_id: str, envelope_id: str,
            results: dict[str, dict[str, Any]]) -> dict[str, Any]:
        """Persist two successful, settled passage-free route probes once."""
        expected = {"default_deepseek_go", "default_luna_go"}
        if (not isinstance(results, dict) or set(results) != expected
                or any(not isinstance(item, dict)
                       or item.get("status") != "passed"
                       or not re.fullmatch(r"wrq_[a-f0-9]{32}", str(item.get("request_id", "")))
                       or not re.fullmatch(r"wx:hc:[a-f0-9]{32}", str(item.get("execution_id", "")))
                       or not re.fullmatch(r"[a-f0-9]{64}", str(item.get("result_sha256", "")))
                       or not re.fullmatch(r"[A-Za-z0-9._:-]{8,160}", str(item.get("reservation_id", "")))
                       for item in results.values())):
            return {"status": "rejected", "error": "route qualification evidence is incomplete"}
        plan = self.get_harness_cultivation_probe_plan(
            proposal_id=proposal_id, envelope_id=envelope_id, allow_spent=True)
        if plan.get("status") != "available":
            return {"status": "rejected", "error": plan.get("reason", "probe plan is unavailable")}
        for route, item in results.items():
            if (item.get("reservation_id") != plan["probes"][route].get("reservation_id")
                    or plan["probes"][route].get("state") != "settled"):
                return {"status": "rejected", "error": "qualification evidence does not match the reserved probe"}
        value = {
            "schema_version": "harness.cultivation-route-qualification.v1",
            "status": "qualified", "proposal_id": proposal_id,
            "envelope_id": envelope_id,
            "routes": {route: "passed" for route in sorted(expected)},
            "evidence": results, "recorded_at": now_iso(),
        }
        with self._database.session() as session:
            budget_row = session.query(orm.Setting).filter_by(
                key=f"{HARNESS_BUDGET_SETTING_KEY}:{proposal_id}").with_for_update().first()
            reservations = (budget_row.value.get("reservations")
                           if budget_row is not None and isinstance(budget_row.value, dict) else None)
            if not isinstance(reservations, dict):
                return {"status": "rejected", "error": "settled probe reservations are missing"}
            for route, item in results.items():
                reservation = reservations.get(item["reservation_id"])
                execution = session.query(orm.WoExecutionLink).filter_by(
                    id=item["execution_id"], route="harness-cultivation").first()
                expected_prefix = f"/worker/{item['request_id']}/{item['result_sha256']}/cost/"
                if (not isinstance(reservation, dict)
                        or reservation.get("operation_kind") != "route_probe"
                        or reservation.get("route") != route
                        or reservation.get("state") != "settled"
                        or reservation.get("execution_id") != item["execution_id"]
                        or not isinstance(execution, orm.WoExecutionLink)
                        or execution.proposal_id != proposal_id
                        or execution.envelope_id != envelope_id
                        or execution.model != route
                        or execution.status != "settled"
                        or not re.search(re.escape(expected_prefix) + r"[a-f0-9]{64}$", execution.external_ref)):
                    return {"status": "rejected", "error": "settled Worker execution evidence does not match the probe record"}
            key = "harness.cultivation.route-qualification.v1"
            prior = session.query(orm.Setting).filter_by(key=key).with_for_update().first()
            if prior is not None:
                if (isinstance(prior.value, dict)
                        and prior.value.get("proposal_id") == proposal_id
                        and prior.value.get("envelope_id") == envelope_id
                        and prior.value.get("routes") == value["routes"]
                        and prior.value.get("evidence") == results):
                    return {"status": "duplicate", **prior.value}
                return {"status": "conflict", "error": "route qualification is already recorded"}
            session.add(orm.Setting(key=key, value=value, updated_at=now_iso()))
        return {"status": "recorded", **value}

    def get_harness_cultivation_settled_probe(
            self, *, proposal_id: str, envelope_id: str, route: str) -> dict[str, Any]:
        """Return settled probe identity only when the persisted execution agrees.

        The result contains no Worker payload. The coordinator must recover and
        revalidate the exact Worker result before admitting it to qualification.
        """
        if route not in {"default_deepseek_go", "default_luna_go"}:
            return {"status": "rejected", "reason": "route is outside the approved probe set"}
        with self._database.session() as session:
            proposal = session.query(orm.WoProposal).filter_by(id=proposal_id).first()
            envelope = session.query(orm.WoWorkEnvelope).filter_by(id=envelope_id).first()
            if (proposal is None or envelope is None
                    or proposal.status not in _HARNESS_APPROVED_PROPOSAL_STATES
                    or proposal.project_key != "harness"
                    or envelope.status != "active"
                    or envelope.authorization_ref != f"proposal:{proposal.id}@v{proposal.version}:{proposal.scope_hash}"):
                return {"status": "rejected", "reason": "approved proposal and active envelope are required"}
            budget_row = session.query(orm.Setting).filter_by(
                key=f"{HARNESS_BUDGET_SETTING_KEY}:{proposal_id}").first()
            budget = budget_row.value if budget_row is not None else None
            reservations = budget.get("reservations") if isinstance(budget, dict) else None
            matches = [(reservation_id, item) for reservation_id, item in
                       (reservations.items() if isinstance(reservations, dict) else [])
                       if isinstance(item, dict) and item.get("operation_kind") == "route_probe"
                       and item.get("route") == route]
            if len(matches) != 1:
                return {"status": "unavailable", "reason": "exactly one route reservation is required"}
            reservation_id, item = matches[0]
            if item.get("state") != "settled" or item.get("revoked") is not False:
                return {"status": "unavailable", "reason": "route reservation is not settled and active"}
            execution_id = item.get("execution_id")
            submission_id = item.get("submission_id")
            execution = session.query(orm.WoExecutionLink).filter_by(
                id=execution_id, route="harness-cultivation").first()
            if (not isinstance(execution, orm.WoExecutionLink)
                    or execution.proposal_id != proposal_id
                    or execution.envelope_id != envelope_id
                    or execution.model != route or execution.status != "settled"
                    or not isinstance(submission_id, str)
                    or execution.external_ref is None):
                return {"status": "unavailable", "reason": "settled execution does not match the authorized route"}
            match = re.search(
                r"/worker/(wrq_[a-f0-9]{32})/([a-f0-9]{64})/cost/([a-f0-9]{64})$",
                execution.external_ref)
            if not match:
                return {"status": "unavailable", "reason": "settled Worker evidence reference is incomplete"}
            result = {
                "status": "available", "proposal_id": proposal_id,
                "envelope_id": envelope_id, "reservation_id": reservation_id,
                "submission_id": submission_id, "route": route,
                "policy": item.get("policy"), "execution_id": execution_id,
                "request_id": match.group(1), "output_sha256": match.group(2),
                "cost_evidence_sha256": match.group(3),
            }
            if route == "default_deepseek_go":
                key = f"harness.cultivation.worker-reconciliation.v1:{execution_id}"
                reconciliation_row = session.query(orm.Setting).filter_by(key=key).first()
                reconciliation = (reconciliation_row.value.get("event")
                                  if reconciliation_row is not None
                                  and isinstance(reconciliation_row.value, dict) else None)
                if (not isinstance(reconciliation, dict)
                        or reconciliation.get("event_type") != "original_worker_result_reconciled_without_redispatch"
                        or reconciliation.get("authority_ref") != "57-HARNESS-02B-CONTRACT-CORRECTION-RECOVERY-AUTHORIZATION.md"
                        or reconciliation.get("proposal_id") != proposal_id
                        or reconciliation.get("envelope_id") != envelope_id
                        or reconciliation.get("reservation_id") != reservation_id
                        or reconciliation.get("submission_id") != submission_id
                        or reconciliation.get("route") != route
                        or reconciliation.get("worker_request_id") != result["request_id"]
                        or reconciliation.get("output_sha256") != result["output_sha256"]
                        or reconciliation.get("cost_evidence_sha256") != result["cost_evidence_sha256"]
                        or reconciliation.get("provider_billing_status") != "unknown"
                        or reconciliation.get("provider_billed_cost_usd") is not None
                        or reconciliation.get("route_qualification") != "not_established"
                        or reconciliation.get("redispatched") is not False):
                    return {"status": "unavailable", "reason": "original DeepSeek reconciliation evidence is missing or contradictory"}
                result["reconciliation"] = reconciliation
                result["worker_execution_id"] = reconciliation.get("worker_execution_id")
            return result

    def provision_harness_cultivation_reservations(
            self, *, proposal_id: str, envelope_id: str, operations: list[dict[str, Any]],
            expires_at: str) -> dict[str, Any]:
        """Provision the fixed four-call R1 plan after a recorded owner approval.

        This method only writes to the database supplied to this service. It
        has no public route here; synthetic qualification uses an isolated DB.
        The existing $5 budget and Setting reservation ledger remain the
        authority for dispatch claims and settlement.
        """
        if (not re.fullmatch(r"[A-Za-z0-9._:-]{1,160}", proposal_id)
                or not re.fullmatch(r"[A-Za-z0-9._:-]{1,160}", envelope_id)
                or not isinstance(operations, list) or len(operations) not in {4, 6}):
            return {"status": "rejected", "error": "HARNESS provisioning requires the exact four-call legacy plan or six-call 02B plan"}
        try:
            expiry = datetime.fromisoformat(expires_at.replace("Z", "+00:00"))
        except (AttributeError, TypeError, ValueError):
            return {"status": "rejected", "error": "reservation expiry is invalid"}
        if expiry.tzinfo is None or expiry <= datetime.now(timezone.utc):
            return {"status": "rejected", "error": "reservation expiry must be in the future"}
        kinds = [item.get("operation_kind") if isinstance(item, dict) else None for item in operations]
        routes = [item.get("route") if isinstance(item, dict) else None for item in operations]
        if len(operations) == 4:
            if (any(kind is not None for kind in kinds)
                    or routes.count("default_deepseek_go") != 1
                    or routes.count("default_luna_go") != 3):
                return {"status": "rejected", "error": "legacy plan must contain one generator and three evaluator operations"}
            kinds = ["generation" if route == "default_deepseek_go" else "evaluation"
                     for route in routes]
        elif (kinds.count("route_probe") != 2 or kinds.count("generation") != 1
              or kinds.count("evaluation") != 3
              or any(kind not in {"route_probe", "generation", "evaluation"} for kind in kinds)
              or sum(kind == "route_probe" and route == "default_deepseek_go"
                     for kind, route in zip(kinds, routes)) != 1
              or sum(kind == "route_probe" and route == "default_luna_go"
                     for kind, route in zip(kinds, routes)) != 1
              or sum(kind == "generation" and route == "default_deepseek_go"
                     for kind, route in zip(kinds, routes)) != 1
              or sum(kind == "evaluation" and route == "default_luna_go"
                     for kind, route in zip(kinds, routes)) != 3):
            return {"status": "rejected", "error": "02B plan must contain one probe per route, one generation and three evaluations"}
        submissions: set[str] = set()
        correlations: set[str] = set()
        total_reserved = 0.0
        plan = []
        for item, operation_kind in zip(operations, kinds):
            if not isinstance(item, dict):
                return {"status": "rejected", "error": "operation plan item is malformed"}
            route = item.get("route")
            policy = ("harness.cultivation.generator" if route == "default_deepseek_go"
                      else "harness.cultivation.evaluator")
            submission = item.get("submission_id")
            correlation = item.get("correlation_id")
            estimated = item.get("estimated_cost_usd")
            reserved = item.get("reserved_usd")
            if (item.get("policy") != policy
                    or not isinstance(submission, str) or not re.fullmatch(r"[A-Za-z0-9._:-]{1,160}", submission)
                    or not isinstance(correlation, str) or not re.fullmatch(r"[A-Za-z0-9._:-]{1,160}", correlation)
                    or submission in submissions or correlation in correlations
                    or isinstance(estimated, bool) or not isinstance(estimated, (int, float))
                    or not math.isfinite(estimated) or estimated < 0
                    or isinstance(reserved, bool) or not isinstance(reserved, (int, float))
                    or not math.isfinite(reserved) or reserved <= 0 or estimated > reserved):
                return {"status": "rejected", "error": "operation identity, route, policy or bounded costs are invalid"}
            submissions.add(submission)
            correlations.add(correlation)
            total_reserved += float(reserved)
            plan.append({"operation_kind": operation_kind,
                         "submission_id": submission, "correlation_id": correlation,
                         "route": route, "policy": policy,
                         "estimated_cost_usd": float(estimated),
                         "reserved_usd": float(reserved)})
        if (len(operations) == 6
                and (total_reserved != 3.0
                     or any(item["reserved_usd"] != 0.5 for item in plan))):
            return {"status": "rejected", "error": "approved six-call plan requires exactly $0.50 reserved for each operation and $3.00 total"}
        if total_reserved > 5.0:
            return {"status": "rejected", "error": "cumulative investigation reservation exceeds $5.00"}
        plan_digest = hashlib.sha256(json.dumps(
            {"proposal_id": proposal_id, "envelope_id": envelope_id,
             "expires_at": expiry.astimezone(timezone.utc).isoformat(), "operations": plan},
            sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        with self._database.session() as session:
            proposal = session.query(orm.WoProposal).filter_by(
                id=proposal_id).with_for_update().first()
            envelope = session.query(orm.WoWorkEnvelope).filter_by(
                id=envelope_id).with_for_update().first()
            if (proposal is None or envelope is None
                    or proposal.status not in _HARNESS_APPROVED_PROPOSAL_STATES
                    or proposal.project_key != "harness"
                    or proposal.action_category != "REQUEST_USER_DECISION"
                    or envelope.status != "active" or envelope.programme_id != "HARNESS-EVOLUTION-01"
                    or envelope.stage_id != "HARNESS-02B"
                    or envelope.acceptance_policy_ref != "harness-candidate-only.v1"
                    or envelope.episode_id != proposal.episode_id):
                return {"status": "rejected", "error": "current approved HARNESS proposal and active 02B envelope are required"}
            try:
                scope = json.loads(proposal.scope)
            except (TypeError, json.JSONDecodeError):
                return {"status": "rejected", "error": "approved HARNESS scope is invalid"}
            if (scope.get("schema") != "mission.harness-cultivation-scope.v1"
                    or scope.get("project_id") != "harness"
                    or proposal.scope != json.dumps(scope, sort_keys=True, separators=(",", ":"))
                    or scope.get("allowed_effects") != ["candidate_artifact"]
                    or scope.get("canonical_source_mutation") is not False):
                return {"status": "rejected", "error": "approved scope is outside the fixed candidate-only R1 boundary"}
            imported_finding_id = _harness_imported_finding_id(
                session, proposal, scope)
            if (imported_finding_id is None
                    or envelope.originating_findings != [imported_finding_id]):
                return {"status": "rejected", "error": "Work Envelope does not bind the exact imported Writer finding evidence"}
            approval_events = session.query(orm.WoProposalEvent).filter_by(
                proposal_id=proposal_id, to_status="approved").all()
            from mission_control.work_observation.proposals import scope_hash_of
            authority_ref = f"proposal:{proposal.id}@v{proposal.version}:{proposal.scope_hash}"
            objective = session.get(orm.WoObjective, envelope.objective_ref)
            approval_recorded = any(
                event.actor.strip().lower() not in {"", "system", "model"}
                for event in approval_events)
            if (not approval_recorded
                    or proposal.scope_hash != scope_hash_of(
                        proposal.action_category, proposal.scope, proposal.exclusions,
                        proposal.acceptance_criteria, proposal.version)
                    or envelope.authorization_ref != authority_ref
                    or objective is None or objective.episode_id != proposal.episode_id
                    or objective.status != "current"
                    or envelope.commission_digest != commission_digest_of(
                        objective.text or "", [], proposal.scope,
                        proposal.acceptance_criteria, authority_ref, [],
                        envelope.acceptance_policy_ref)):
                return {"status": "rejected", "error": "a recorded human owner approval is required"}
            key = f"{HARNESS_BUDGET_SETTING_KEY}:{proposal_id}"
            row = session.query(orm.Setting).filter_by(key=key).with_for_update().first()
            if row is not None:
                existing = row.value
                if existing.get("plan_sha256") != plan_digest:
                    return {"status": "conflict", "error": "approved proposal already has a different reservation plan"}
                return {"status": "duplicate", "investigation_id": proposal_id,
                        "ceiling_usd": 5.0, "reserved_total_usd": total_reserved,
                        "reservations": existing.get("reservations", {})}
            reservations = {}
            for operation in plan:
                reservation_id = "hcr-" + uuid.uuid4().hex
                reservations[reservation_id] = {
                    **operation, "authorization_id": proposal_id,
                    "expires_at": expiry.astimezone(timezone.utc).isoformat(),
                    "revoked": False, "state": "reserved",
                }
            session.add(orm.Setting(key=key, value={
                "schema_version": "harness.cultivation-budget.v1",
                "investigation_id": proposal_id, "plan_sha256": plan_digest,
                "ceiling_usd": 5.0, "settled_allowance_usd": 0.0,
                "provider_billing_status": "unknown", "actual_billed_cost_usd": None,
                "reservations": reservations,
            }, updated_at=now_iso()))
        return {"status": "provisioned", "investigation_id": proposal_id,
                "ceiling_usd": 5.0, "reserved_total_usd": total_reserved,
                "reservations": reservations}

    def authorize_harness_cultivation_operation(
            self, *, envelope_id: str, submission_id: str, correlation_id: str,
            route: str, policy: str, operation_kind: str | None = None,
            **scope: Any) -> dict[str, Any]:
        """Resolve one exact owner-approved operation and reservation.

        This is a read-only grant builder. The durable dispatch claim repeats
        approval, scope, reservation and expiry checks atomically before any
        Worker request, so this method cannot consume or extend authority.
        """
        expected_policy = {
            "default_deepseek_go": "harness.cultivation.generator",
            "default_luna_go": "harness.cultivation.evaluator",
        }.get(route)
        if expected_policy != policy:
            return {"status": "rejected", "reason": "route/policy pair is not qualified"}
        expected_kind = operation_kind or (
            "generation" if route == "default_deepseek_go" else "evaluation")
        from mission_control.harness_cultivation import cultivation_envelope_scope
        candidate_id = scope.get("candidate_id")
        purpose_revision = scope.get("purpose_revision")
        try:
            exact_scope = cultivation_envelope_scope(
                candidate_id=candidate_id, purpose_revision=purpose_revision)
        except (TypeError, ValueError):
            return {"status": "rejected", "reason": "candidate scope is invalid"}
        proposal_id = None
        with self._database.session() as session:
            envelope = session.query(orm.WoWorkEnvelope).filter_by(
                id=envelope_id).first()
            if envelope is None or envelope.status != "active":
                return {"status": "rejected", "reason": "active Work Envelope is missing"}
            proposal_id = envelope.authorization_ref.split(":", 1)[1].split("@", 1)[0] \
                if isinstance(envelope.authorization_ref, str) and envelope.authorization_ref.startswith("proposal:") else None
            if not isinstance(proposal_id, str):
                return {"status": "rejected", "reason": "Work Envelope lacks approved proposal authority"}
            proposal = session.query(orm.WoProposal).filter_by(id=proposal_id).first()
            if (proposal is None
                    or proposal.status not in _HARNESS_APPROVED_PROPOSAL_STATES
                    or proposal.project_key != "harness"
                    or proposal.action_category != "REQUEST_USER_DECISION"
                    or proposal.scope != exact_scope):
                return {"status": "rejected", "reason": "approved proposal does not bind this exact candidate scope"}
            approval_events = session.query(orm.WoProposalEvent).filter_by(
                proposal_id=proposal_id, to_status="approved").all()
            if not any(event.actor.strip().lower() not in {"", "system", "model"}
                       for event in approval_events):
                return {"status": "rejected", "reason": "recorded human owner approval is missing"}
            from mission_control.work_observation.proposals import scope_hash_of
            if proposal.scope_hash != scope_hash_of(
                    proposal.action_category, proposal.scope, proposal.exclusions,
                    proposal.acceptance_criteria, proposal.version):
                return {"status": "rejected", "reason": "approved proposal scope hash is stale"}
            if envelope.authorization_ref != f"proposal:{proposal.id}@v{proposal.version}:{proposal.scope_hash}":
                return {"status": "rejected", "reason": "Work Envelope approval reference is stale"}
            try:
                scope_doc = json.loads(proposal.scope)
            except (TypeError, json.JSONDecodeError):
                return {"status": "rejected", "reason": "approved HARNESS scope is invalid"}
            imported_finding_id = _harness_imported_finding_id(
                session, proposal, scope_doc)
            if (imported_finding_id is None
                    or envelope.originating_findings != [imported_finding_id]
                    or envelope.programme_id != "HARNESS-EVOLUTION-01"
                    or envelope.stage_id != "HARNESS-02B"
                    or envelope.acceptance_policy_ref != "harness-candidate-only.v1"):
                return {"status": "rejected", "reason": "active envelope does not bind the exact approved imported finding"}
            key = f"{HARNESS_BUDGET_SETTING_KEY}:{proposal_id}"
            row = session.query(orm.Setting).filter_by(key=key).first()
            budget = row.value if row is not None else None
            reservations = budget.get("reservations") if isinstance(budget, dict) else None
            if (not isinstance(budget, dict)
                    or budget.get("schema_version") != "harness.cultivation-budget.v1"
                    or budget.get("investigation_id") != proposal_id
                    or not isinstance(reservations, dict)):
                return {"status": "rejected", "reason": "approved operation reservation is missing"}
            matches = [item for item in reservations.values()
                       if isinstance(item, dict)
                       and item.get("operation_kind", expected_kind) == expected_kind
                       and item.get("submission_id") == submission_id
                       and item.get("correlation_id") == correlation_id
                       and item.get("route") == route and item.get("policy") == policy]
            if len(matches) != 1:
                return {"status": "rejected", "reason": "exact unambiguous operation reservation is missing"}
            reservation = matches[0]
            expiry = reservation.get("expires_at")
            try:
                expires = datetime.fromisoformat(expiry.replace("Z", "+00:00"))
            except (AttributeError, TypeError, ValueError):
                return {"status": "rejected", "reason": "operation reservation expiry is invalid"}
            if (expires.tzinfo is None or expires <= datetime.now(timezone.utc)
                    or reservation.get("state") != "reserved"
                    or reservation.get("revoked") is not False
                    or reservation.get("authorization_id") != proposal_id):
                return {"status": "rejected", "reason": "operation reservation is expired, revoked or already claimed"}
            reserved = reservation.get("reserved_usd")
            estimated = reservation.get("estimated_cost_usd")
            if (not isinstance(reserved, (int, float)) or isinstance(reserved, bool)
                    or not math.isfinite(reserved) or not isinstance(estimated, (int, float))
                    or isinstance(estimated, bool) or not math.isfinite(estimated)
                    or estimated < 0 or reserved <= 0 or estimated > reserved):
                return {"status": "rejected", "reason": "operation reservation amounts are invalid"}
            active_total = sum(float(item.get("reserved_usd", 0))
                               for item in reservations.values()
                               if isinstance(item, dict) and item.get("state") in {"reserved", "claimed"})
            settled = budget.get("settled_allowance_usd", 0)
            if (not isinstance(settled, (int, float)) or isinstance(settled, bool)
                    or not math.isfinite(settled) or settled < 0
                    or active_total + settled > 5.0):
                return {"status": "rejected", "reason": "investigation commitment exceeds the $5 ceiling"}
            reservation_id = next((key for key, value in reservations.items()
                                   if value is reservation), None)
            if not isinstance(reservation_id, str):
                return {"status": "rejected", "reason": "reservation identity is unavailable"}
            budget_grant = {
                "reserved": True, "reservation_id": reservation_id,
                "investigation_id": proposal_id, "submission_id": submission_id,
                "authorization_id": proposal_id, "revoked": False,
                "ceiling_usd": 5.0, "reserved_usd": float(reserved),
                "estimated_cost_usd": float(estimated),
                "cumulative_committed_usd": active_total + float(settled),
            }
            grant = {
                "status": "authorized", "stage_id": "HARNESS-02B",
                "project_id": "harness", "purpose_revision": purpose_revision,
                "candidate_id": candidate_id, "finding_id": scope.get("finding_id"),
                "source_sha256": scope.get("source_sha256"),
                "writer_report_id": scope.get("writer_report_id"),
                "writer_report_fingerprint": scope.get("writer_report_fingerprint"),
                "envelope_id": envelope_id,
                "commission_digest": scope.get("commission_digest"),
                "submission_id": submission_id, "correlation_id": correlation_id,
                "allowed_effects": scope.get("allowed_effects"),
                "route": route, "policy": policy,
                "data_policy": scope.get("data_policy"),
                "data_disclosure_scope": scope.get("data_disclosure_scope"),
                "max_invocations": scope.get("max_invocations"),
                "max_input_tokens": scope.get("max_input_tokens"),
                "max_output_tokens": scope.get("max_output_tokens"),
                "timeout_ms": scope.get("timeout_ms"),
                "fallback": scope.get("fallback"),
                "result_retention": scope.get("result_retention"),
                "authorization_id": proposal_id, "proposal_id": proposal_id,
                "expires_at": expiry, "revoked": False, "budget": budget_grant,
            }
            if scope.get("candidate_sha256") is not None:
                grant.update({key: scope.get(key) for key in (
                    "candidate_sha256", "generation_request_id", "worker_request_id")})
        return grant

    def revoke_harness_cultivation_reservation(self, *, proposal_id: str,
                                              reservation_id: str, actor: str,
                                              reason: str) -> dict[str, Any]:
        """Owner-revoke an unclaimed reservation; claimed work stays reconcilable."""
        if (not actor.strip() or actor.strip().lower() in {"system", "model"}
                or not reason.strip() or len(reason) > 400):
            return {"status": "rejected", "error": "human actor and bounded revocation reason are required"}
        key = f"{HARNESS_BUDGET_SETTING_KEY}:{proposal_id}"
        with self._database.session() as session:
            row = session.query(orm.Setting).filter_by(key=key).with_for_update().first()
            if row is None or not isinstance(row.value, dict):
                return {"status": "rejected", "error": "HARNESS investigation reservation is missing"}
            reservations = row.value.get("reservations")
            item = reservations.get(reservation_id) if isinstance(reservations, dict) else None
            if not isinstance(item, dict):
                return {"status": "rejected", "error": "HARNESS reservation identity is unknown"}
            if item.get("state") != "reserved" or item.get("revoked") is not False:
                return {"status": "rejected", "error": "only an unclaimed active reservation can be revoked"}
            updated_item = {**item, "state": "released", "revoked": True,
                            "revoked_by": actor.strip()[:120],
                            "revocation_reason": reason.strip(),
                            "revoked_at": now_iso()}
            row.value = {**row.value, "reservations": {**reservations,
                                                           reservation_id: updated_item}}
            row.updated_at = now_iso()
        return {"status": "revoked", "reservation_id": reservation_id}

    # -- registration -----------------------------------------------------
    def register_envelope(self, *, episode_id: str,
                          objective_id: str,
                          requirement_ids: list[str] | None = None,
                          repositories: list[str] | None = None,
                          scope: str = "",
                          acceptance_criteria: str = "",
                          acceptance_policy_ref: str = "w6b-v1",
                          programme_id: str = "WORK-OUTCOME-01",
                          stage_id: str = "W8",
                          parent_work_id: str | None = None,
                          originating_findings: list[str] | None = None,
                          authorization_proposal_id: str | None = None,
                          authorization_note: str = "",
                          actor: str = "") -> dict[str, Any]:
        """Register prospective work. Authorization is an approved
        wo_proposal (pinned to id+version+scope_hash) or an explicit
        human attestation. No auto-authorization."""
        episode_id = (episode_id or "")[:160]
        requirement_ids = [r[:64] for r in requirement_ids or []][:50]
        repositories = [r[:160] for r in repositories or []][:20]
        originating_findings = [f[:64] for f in originating_findings or []][:50]
        if not episode_id or not objective_id:
            return {"status": "rejected",
                    "error": "episode_id and objective_id are required"}
        with self._database.session() as session:
            ep = session.get(orm.WoEpisode, episode_id)
            if ep is None:
                return {"status": "unknown_episode"}
            obj = session.get(orm.WoObjective, objective_id)
            if obj is None or obj.episode_id != episode_id:
                return {"status": "rejected",
                        "error": "objective must belong to the episode"}
            reqs = session.query(orm.WoRequirement).filter(
                orm.WoRequirement.id.in_(requirement_ids)).all() \
                if requirement_ids else []
            if len({r.id for r in reqs}) != len(set(requirement_ids)):
                return {"status": "rejected",
                        "error": "unknown requirement id in requirement_ids"}
            if any(r.episode_id != episode_id for r in reqs):
                return {"status": "rejected",
                        "error": "all requirements must belong to the episode"}
            forRid = {r.id for r in reqs}
            known_repos = {r.repo_uid for r in session.query(
                orm.GitRepository).all()}
            for repo_uid in repositories:
                if repo_uid not in known_repos:
                    return {"status": "rejected",
                            "error": f"unknown repository: {repo_uid[:80]}"}
            for f in originating_findings:
                if session.get(orm.WoFinding, f) is None:
                    return {"status": "rejected",
                            "error": f"unknown originating finding: {f}"}
            auth_ref = ""
            if authorization_proposal_id:
                p = session.get(orm.WoProposal,
                                authorization_proposal_id)
                if p is None:
                    return {"status": "rejected",
                            "error": "unknown authorization proposal"}
                # The manual handoff transition preserves the approval and moves
                # the proposal to queued. SC4 can bind that approval after handoff.
                if p.status not in {"approved", "queued"}:
                    return {"status": "rejected",
                            "error": "authorization proposal is not approved"}
                auth_ref = (f"proposal:{p.id}@v{p.version}:"
                            f"{p.scope_hash}")
            else:
                if not actor.strip() or not authorization_note.strip():
                    return {"status": "rejected",
                            "error": "direct authorization requires human "
                                     "actor + note (no auto-authorization)"}
                if actor.strip().lower() in ("system", "model"):
                    return {"status": "rejected",
                            "error": "authorization requires a human actor"}
                auth_ref = (f"human:{actor.strip()[:80]}:"
                            f"{authorization_note.strip()[:200]}")
            req_entries = [{"id": rid, "v": next(
                r.version for r in reqs if r.id == rid)}
                for rid in sorted(set(requirement_ids))
                if rid in forRid]
            digest = commission_digest_of(
                obj.text or "", req_entries, scope[:2000],
                acceptance_criteria[:2000], auth_ref, repositories,
                acceptance_policy_ref[:64])
            prev = session.query(orm.WoWorkEnvelope).filter(
                orm.WoWorkEnvelope.episode_id == episode_id,
                orm.WoWorkEnvelope.status == "active").order_by(
                orm.WoWorkEnvelope.version.desc()).with_for_update().first()
            if prev is not None:
                active_sc4 = session.query(orm.WoExecutionLink).filter_by(
                    envelope_id=prev.id, route="stephanie-sc3", status="running").with_for_update().first()
                if active_sc4 is not None:
                    return {"status": "rejected",
                            "error": "an SC4 execution claim is running; this Work Envelope cannot be superseded"}
            if prev is not None and prev.commission_digest == digest:
                return {"status": "duplicate", "envelope_id": prev.id,
                        "version": prev.version}
            version = (prev.version + 1) if prev is not None else 1
            eid = "we:" + uuid.uuid4().hex[:16]
            now = now_iso()
            session.add(orm.WoWorkEnvelope(
                id=eid, episode_id=episode_id, schema_version=SCHEMA,
                programme_id=programme_id[:80], stage_id=stage_id[:32],
                objective_ref=objective_id,
                requirement_refs=req_entries,
                repositories=repositories,
                commission_digest=digest, authorization_ref=auth_ref,
                acceptance_policy_ref=acceptance_policy_ref[:64],
                parent_work_id=parent_work_id,
                originating_findings=originating_findings,
                version=version, status="active",
                supersedes=prev.id if prev is not None else None,
                observed_at=now, created_at=now))
            if prev is not None:
                prev.status = "superseded"
        return {"status": "completed", "envelope_id": eid,
                "version": version, "commission_digest": digest,
                "requirement_versions": req_entries}

    # -- execution linkage --------------------------------------------------
    def link_execution(self, *, envelope_id: str, route: str = "manual",
                       external_ref: str = "", model: str = "",
                       session_id: str = "", commit_sha: str = "",
                       test_receipt_ref: str = "", review_ref: str = "",
                       status: str = "handed_off",
                       proposal_id: str = "") -> dict[str, Any]:
        """Attach execution evidence to an envelope. Every cited ref is
        resolved (sessions, commits, receipts, reviews) or the call is
        rejected — the docstring promise from W7 review F1. Recording
        only; never starts execution."""
        if route != "manual":
            return {"status": "rejected",
                    "error": "only the manual route is offered in this "
                             "environment"}
        if status not in LINK_STATUSES:
            return {"status": "rejected",
                    "error": f"unknown link status: {status[:32]}"}
        with self._database.session() as session:
            env = session.get(orm.WoWorkEnvelope, envelope_id)
            if env is None:
                return {"status": "unknown_envelope"}
            if proposal_id:
                p = session.get(orm.WoProposal, proposal_id)
                if p is None:
                    return {"status": "rejected",
                            "error": "unknown proposal id"}
            commit_refs = {a.target_ref.split(":", 1)[-1].lower()
                           for a in session.query(
                               orm.WoEpisodeAssociation).filter(
                               orm.WoEpisodeAssociation.episode_id ==
                               env.episode_id,
                               orm.WoEpisodeAssociation.assoc_type ==
                               "commit",
                               orm.WoEpisodeAssociation.valid == 1).all()}
            if commit_sha and commit_sha.lower() not in commit_refs:
                if not self._git_object_exists(env, commit_sha):
                    return {"status": "rejected",
                            "error": "commit_sha resolves to neither a "
                                     "linked episode commit nor a known "
                                     "repo object"}
            if session_id and not self._session_exists(session_id):
                return {"status": "rejected",
                        "error": "session_id not found in observations"}
            if test_receipt_ref and session.query(orm.AitestReceipt).filter(
                    orm.AitestReceipt.execution_id ==
                    test_receipt_ref).first() is None:
                return {"status": "rejected",
                        "error": "test receipt not found"}
            if review_ref and session.get(orm.GitReview,
                                          review_ref) is None:
                return {"status": "rejected",
                        "error": "review not found"}
            lid = "wx:" + uuid.uuid4().hex[:16]
            now = now_iso()
            session.add(orm.WoExecutionLink(
                id=lid, proposal_id=proposal_id,
                route="manual", external_ref=external_ref[:300],
                model=model[:120], status=status,
                started_at=now, finished_at="", cost_usd=0.0,
                session_id=session_id[:160], commit_sha=commit_sha[:80],
                test_receipt_ref=test_receipt_ref[:160],
                review_ref=review_ref[:160], envelope_id=envelope_id,
                created_at=now))
        return {"status": "completed", "execution_id": lid,
                "envelope_id": envelope_id}

    def link_verified_stephanie_execution(self, *, envelope_id: str,
                                          proposal_id: str,
                                          external_ref: str,
                                          status: str = "reported_complete") -> dict[str, Any]:
        """Link a result already digest-verified by Mission's SC4 adapter.

        This records Work Outcome provenance only; it does not dispatch. The
        caller must pass the opaque content-addressed SC4 reference after
        verifying the returned Stephanie result and artifact digest.
        """
        if status not in {"reported_complete", "failed"} or not external_ref.startswith("stephanie-sc3://"):
            return {"status": "rejected", "error": "invalid verified Stephanie execution reference"}
        with self._database.session() as session:
            env = session.query(orm.WoWorkEnvelope).filter_by(id=envelope_id).with_for_update().first()
            proposal = session.query(orm.WoProposal).filter_by(id=proposal_id).with_for_update().first()
            if env is None or proposal is None:
                return {"status": "rejected", "error": "envelope or proposal is missing"}
            expected_auth = f"proposal:{proposal.id}@v{proposal.version}:{proposal.scope_hash}"
            if (env.status != "active" or proposal.status not in {"running", "reported_complete"}
                    or env.episode_id != proposal.episode_id
                    or env.authorization_ref != expected_auth):
                return {"status": "rejected", "error": "Work Envelope no longer matches approved authority"}
            base_ref = external_ref.rsplit("/", 1)[0]
            existing = session.query(orm.WoExecutionLink).filter(
                orm.WoExecutionLink.envelope_id == envelope_id,
                orm.WoExecutionLink.route == "stephanie-sc3",
                orm.WoExecutionLink.external_ref.in_((base_ref, external_ref)) |
                orm.WoExecutionLink.external_ref.like(base_ref + "/%")).with_for_update().first()
            if existing is not None:
                if existing.status in {"running", "reported_complete"}:
                    existing.status = status
                    existing.external_ref = external_ref[:300]
                    existing.finished_at = now_iso()
                    if proposal.status == "running":
                        proposal.status = "reported_complete" if status == "reported_complete" else "failed"
                        session.add(orm.WoProposalEvent(
                            id=uuid.uuid4().hex[:16], proposal_id=proposal.id,
                            from_status="running", to_status=proposal.status,
                            actor="mission-integration", reason="verified Stephanie result linked to Work Outcome",
                            created_at=now_iso()))
                return {"status": "duplicate", "execution_id": existing.id,
                        "envelope_id": envelope_id}
        return {"status": "rejected", "error": "dispatch reservation is missing; no result can be linked"}

    def reserve_stephanie_dispatch(self, *, envelope_id: str, proposal_id: str,
                                   expected_scope: str, external_ref: str) -> dict[str, Any]:
        """Atomically consume approved scope and create the Work Outcome run claim."""
        if not external_ref.startswith("stephanie-sc3://"):
            return {"status": "rejected", "error": "invalid experiment identity"}
        with self._database.session() as session:
            proposal = session.query(orm.WoProposal).filter_by(id=proposal_id).with_for_update().first()
            envelope = session.query(orm.WoWorkEnvelope).filter_by(id=envelope_id).with_for_update().first()
            if proposal is None or envelope is None:
                return {"status": "rejected", "error": "proposal or envelope is missing"}
            if proposal.action_category != "REQUEST_USER_DECISION" or proposal.scope != expected_scope:
                return {"status": "rejected", "error": "proposal scope does not match the frozen experiment"}
            from mission_control.work_observation.proposals import scope_hash_of
            if proposal.scope_hash != scope_hash_of(proposal.action_category, proposal.scope,
                    proposal.exclusions, proposal.acceptance_criteria, proposal.version):
                return {"status": "rejected", "error": "proposal approval scope is stale"}
            authority_ref = f"proposal:{proposal.id}@v{proposal.version}:{proposal.scope_hash}"
            scope_doc = json.loads(proposal.scope)
            if (scope_doc.get("authorized_requirement_refs") != []
                    or scope_doc.get("authorized_repositories") != []
                    or scope_doc.get("acceptance_policy_ref") != "w6b-v1"
                    or _jl(envelope.requirement_refs) != []
                    or _jl(envelope.repositories) != []
                    or envelope.acceptance_policy_ref != "w6b-v1"):
                return {"status": "rejected", "error": "SC4 fixture authority requires empty requirement/repository scope and w6b-v1 acceptance policy"}
            if (proposal.status not in {"approved", "queued", "running", "reported_complete"}
                    or envelope.status != "active" or envelope.episode_id != proposal.episode_id
                    or envelope.authorization_ref != authority_ref
                    or envelope.objective_ref != scope_doc.get("objective_id")
                    or _jl(envelope.originating_findings) != [scope_doc.get("finding_id")]):
                return {"status": "rejected", "error": "proposal or Work Envelope authority is no longer compatible"}
            objective = session.get(orm.WoObjective, envelope.objective_ref)
            if objective is None or objective.episode_id != proposal.episode_id or objective.status != "current":
                return {"status": "rejected", "error": "authorized Work Objective is no longer current"}
            objective_digest = hashlib.sha256(json.dumps(
                {"id": objective.id, "text": objective.text, "version": objective.version},
                sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()
            if (scope_doc.get("objective_version") != objective.version
                    or scope_doc.get("objective_digest") != objective_digest):
                return {"status": "rejected", "error": "authorized Work Objective changed"}
            expected_envelope_digest = commission_digest_of(
                objective.text or "", _jl(envelope.requirement_refs), proposal.scope,
                proposal.acceptance_criteria, authority_ref, _jl(envelope.repositories),
                envelope.acceptance_policy_ref)
            if envelope.commission_digest != expected_envelope_digest:
                return {"status": "rejected", "error": "Work Envelope commission does not match approved scope"}
            finding_ids = [row.finding_id for row in session.query(orm.WoProposalFinding).filter_by(proposal_id=proposal.id).all()]
            if scope_doc.get("finding_id") not in finding_ids:
                return {"status": "rejected", "error": "authorized finding is not attached to this proposal"}
            existing = session.query(orm.WoExecutionLink).filter_by(
                envelope_id=envelope_id, route="stephanie-sc3").filter(
                    orm.WoExecutionLink.external_ref.like(external_ref + "%")).with_for_update().first()
            if proposal.status in {"running", "reported_complete"}:
                if existing is None or (proposal.status == "running" and existing.status != "running"):
                    return {"status": "rejected", "error": "existing exact dispatch reservation is missing or inconsistent"}
                return {"status": "duplicate", "execution_id": existing.id,
                        "execution_status": existing.status, "envelope_id": envelope_id}
            if existing is not None:
                return {"status": "rejected", "error": "dispatch reservation exists without matching approved proposal state"}
            if proposal.status == "approved":
                proposal.status = "queued"
                session.add(orm.WoProposalEvent(id=uuid.uuid4().hex[:16], proposal_id=proposal.id,
                    from_status="approved", to_status="queued", actor="mission-integration",
                    reason="exact SC4 experiment authority reserved", created_at=now_iso()))
            if proposal.status == "queued":
                proposal.status = "running"
                session.add(orm.WoProposalEvent(id=uuid.uuid4().hex[:16], proposal_id=proposal.id,
                    from_status="queued", to_status="running", actor="mission-integration",
                    reason="bounded Stephanie dispatch claim created", created_at=now_iso()))
            execution_id = "wx:" + uuid.uuid4().hex[:16]
            now = now_iso()
            session.add(orm.WoExecutionLink(id=execution_id, proposal_id=proposal_id,
                route="stephanie-sc3", external_ref=external_ref[:300],
                model="deterministic-fixture", status="running", started_at=now,
                finished_at="", cost_usd=0.0, envelope_id=envelope_id, created_at=now))
        return {"status": "reserved", "execution_id": execution_id,
                "envelope_id": envelope_id, "route": "stephanie-sc3"}

    def claim_harness_cultivation_dispatch(
            self, *, envelope_id: str, proposal_id: str, expected_scope: str,
            expected_commission_digest: str, submission_id: str,
            correlation_id: str, authorization_id: str,
            reservation_id: str, expected_model_route: str,
            expected_policy: str, estimated_cost_usd: float,
            reserved_usd: float) -> dict[str, Any]:
        """Atomically claim one exact HARNESS cultivation submission.

        The existing WoExecutionLink table is the durable claim store. A
        deterministic primary key prevents concurrent duplicate inserts even
        on databases where SELECT FOR UPDATE is advisory. Reusing the
        submission ID with changed authority or scope is rejected. This does
        not create HARNESS-02B authorization or a financial reservation.
        """
        values = (envelope_id, proposal_id, submission_id, correlation_id,
                  authorization_id, reservation_id, expected_model_route,
                  expected_policy)
        if any(not isinstance(value, str) or not value.strip() or len(value) > 160
               for value in values):
            return {"status": "rejected", "error": "cultivation claim identities are invalid"}
        if authorization_id != proposal_id:
            return {"status": "rejected", "error": "HARNESS approval must resolve to its authoritative proposal record"}
        policy_for_route = {
            "default_deepseek_go": "harness.cultivation.generator",
            "default_luna_go": "harness.cultivation.evaluator",
        }
        if policy_for_route.get(expected_model_route) != expected_policy:
            return {"status": "rejected", "error": "requested HARNESS route and policy are not a qualified pair"}
        if (isinstance(estimated_cost_usd, bool) or not isinstance(estimated_cost_usd, (int, float))
                or not math.isfinite(estimated_cost_usd) or estimated_cost_usd < 0
                or isinstance(reserved_usd, bool) or not isinstance(reserved_usd, (int, float))
                or not math.isfinite(reserved_usd) or reserved_usd <= 0):
            return {"status": "rejected", "error": "HARNESS reservation amounts must be finite non-boolean numbers"}
        if not re.fullmatch(r"[a-f0-9]{32}", expected_commission_digest):
            return {"status": "rejected", "error": "cultivation commission digest is invalid"}
        from mission_control.work_observation.proposals import scope_hash_of
        try:
            scope_doc = json.loads(expected_scope)
        except (TypeError, json.JSONDecodeError):
            return {"status": "rejected", "error": "cultivation approval scope is not valid JSON"}
        scope_digest = hashlib.sha256(expected_scope.encode("utf-8")).hexdigest()
        claim_digest = hashlib.sha256(json.dumps({
            "envelope_id": envelope_id, "proposal_id": proposal_id,
            "scope_digest": scope_digest, "commission_digest": expected_commission_digest,
            "submission_id": submission_id, "correlation_id": correlation_id,
            "authorization_id": authorization_id, "reservation_id": reservation_id,
            "model_route": expected_model_route, "policy": expected_policy,
        }, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        execution_id = "wx:hc:" + hashlib.sha256(submission_id.encode()).hexdigest()[:32]
        external_ref = "harness-cultivation://" + claim_digest
        with self._database.session() as session:
            proposal = session.query(orm.WoProposal).filter_by(
                id=proposal_id).with_for_update().first()
            envelope = session.query(orm.WoWorkEnvelope).filter_by(
                id=envelope_id).with_for_update().first()
            if proposal is None or envelope is None:
                return {"status": "rejected", "error": "approved proposal or Work Envelope is missing"}
            if (proposal.status not in _HARNESS_APPROVED_PROPOSAL_STATES
                    or proposal.project_key != "harness"
                    or proposal.action_category != "REQUEST_USER_DECISION"
                    or proposal.scope != expected_scope
                    or proposal.scope_hash != scope_hash_of(
                        proposal.action_category, proposal.scope, proposal.exclusions,
                        proposal.acceptance_criteria, proposal.version)):
                return {"status": "rejected", "error": "HARNESS approval is not current, approved and exact-scope"}
            authority_ref = f"proposal:{proposal.id}@v{proposal.version}:{proposal.scope_hash}"
            events = session.query(orm.WoProposalEvent).filter_by(
                proposal_id=proposal.id, to_status="approved").all()
            objective = session.get(orm.WoObjective, envelope.objective_ref)
            imported_finding_id = _harness_imported_finding_id(
                session, proposal, scope_doc)
            if (not any(event.actor.strip().lower() not in {"", "system", "model"}
                        for event in events)
                    or imported_finding_id is None
                    or envelope.authorization_ref != authority_ref
                    or envelope.status != "active"
                    or envelope.programme_id != "HARNESS-EVOLUTION-01"
                    or envelope.stage_id != "HARNESS-02B"
                    or envelope.requirement_refs != []
                    or envelope.repositories != []
                    or envelope.acceptance_policy_ref != "harness-candidate-only.v1"
                    or envelope.originating_findings != [imported_finding_id]
                    or envelope.episode_id != proposal.episode_id
                    or objective is None or objective.episode_id != proposal.episode_id
                    or objective.status != "current"
                    or envelope.commission_digest != expected_commission_digest
                    or envelope.commission_digest != commission_digest_of(
                        objective.text or "", [], proposal.scope,
                        proposal.acceptance_criteria, authority_ref, [],
                        envelope.acceptance_policy_ref)):
                return {"status": "rejected", "error": "approval event or active envelope binding is invalid"}
            existing = session.get(orm.WoExecutionLink, execution_id)
            if existing is not None:
                if (existing.route != "harness-cultivation"
                        or not (existing.external_ref == external_ref
                                or existing.external_ref.startswith(external_ref + "/"))
                        or existing.envelope_id != envelope_id
                        or existing.proposal_id != proposal_id
                        or existing.model != expected_model_route):
                    return {"status": "rejected", "error": "submission identity was reused with altered scope"}
                return {"status": "duplicate", "execution_id": execution_id,
                        "execution_status": existing.status, "envelope_id": envelope_id}
            budget_row = session.query(orm.Setting).filter_by(
                key=f"{HARNESS_BUDGET_SETTING_KEY}:{proposal_id}").with_for_update().first()
            if budget_row is None or not isinstance(budget_row.value, dict):
                return {"status": "rejected", "error": "persistent HARNESS investigation reservation is missing"}
            budget = budget_row.value
            reservations = budget.get("reservations")
            if (budget.get("schema_version") != "harness.cultivation-budget.v1"
                    or budget.get("investigation_id") != proposal_id
                    or not isinstance(reservations, dict)):
                return {"status": "rejected", "error": "HARNESS investigation budget record is invalid"}

            def valid_money(value: Any) -> bool:
                return (not isinstance(value, bool) and isinstance(value, (int, float))
                        and math.isfinite(value) and value >= 0)

            ceiling = budget.get("ceiling_usd")
            settled = budget.get("settled_allowance_usd")
            if (not valid_money(ceiling) or ceiling != 5.0
                    or not valid_money(settled)
                    or budget.get("provider_billing_status") not in {"unknown", "observed"}
                    or (budget.get("provider_billing_status") == "unknown"
                        and budget.get("actual_billed_cost_usd") is not None)
                    or (budget.get("provider_billing_status") == "observed"
                        and not valid_money(budget.get("actual_billed_cost_usd")))):
                return {"status": "rejected", "error": "HARNESS budget accounting record is invalid"}
            active_reserved = 0.0
            for entry in reservations.values():
                if not isinstance(entry, dict):
                    return {"status": "rejected", "error": "HARNESS reservation entry is malformed"}
                if entry.get("state") not in {"reserved", "claimed", "settled", "released"}:
                    return {"status": "rejected", "error": "HARNESS reservation state is invalid"}
                if entry.get("state") in {"reserved", "claimed"}:
                    amount = entry.get("reserved_usd")
                    if not valid_money(amount):
                        return {"status": "rejected", "error": "HARNESS reservation amount is invalid"}
                    active_reserved += amount
            if settled + active_reserved > ceiling:
                return {"status": "rejected", "error": "cumulative HARNESS investigation commitment exceeds $5.00"}
            reservation = reservations.get(reservation_id)
            if not isinstance(reservation, dict):
                return {"status": "rejected", "error": "HARNESS reservation identity is unknown"}
            model_route = reservation.get("route")
            route_policy = {
                "default_deepseek_go": "harness.cultivation.generator",
                "default_luna_go": "harness.cultivation.evaluator",
            }.get(model_route)
            if (route_policy is None
                    or reservation.get("policy") != route_policy
                    or route_policy != expected_policy
                    or model_route != expected_model_route):
                return {"status": "rejected", "error": "HARNESS reservation route/policy does not match the requested execution"}
            expiry = reservation.get("expires_at")
            try:
                expires = datetime.fromisoformat(expiry.replace("Z", "+00:00"))
            except (AttributeError, TypeError, ValueError):
                return {"status": "rejected", "error": "HARNESS reservation expiry is invalid"}
            if (expires.tzinfo is None or expires <= datetime.now(timezone.utc)
                    or reservation.get("revoked") is not False
                    or reservation.get("state") != "reserved"
                    or reservation.get("submission_id") != submission_id
                    or reservation.get("authorization_id") != authorization_id
                    or not valid_money(reservation.get("estimated_cost_usd"))
                    or not valid_money(reservation.get("reserved_usd"))
                    or reservation.get("estimated_cost_usd") != estimated_cost_usd
                    or reservation.get("reserved_usd") != reserved_usd
                    or not valid_money(estimated_cost_usd)
                    or not valid_money(reserved_usd)
                    or estimated_cost_usd > reserved_usd):
                return {"status": "rejected", "error": "HARNESS reservation is stale, revoked, reused or does not bind this submission"}
            reservations = {**reservations, reservation_id: {
                **reservation, "state": "claimed", "execution_id": execution_id}}
            budget_row.value = {**budget, "reservations": reservations}
            budget_row.updated_at = now_iso()
            session.add(orm.WoExecutionLink(
                id=execution_id, proposal_id=proposal_id, route="harness-cultivation",
                external_ref=external_ref, model=model_route, status="running",
                started_at=now_iso(), finished_at="", cost_usd=0.0,
                envelope_id=envelope_id, created_at=now_iso()))
        return {"status": "claimed", "execution_id": execution_id,
                "envelope_id": envelope_id, "route": "harness-cultivation"}

    def record_harness_worker_output(self, *, execution_id: str,
                                    worker_request_id: str,
                                    output_digest: str,
                                    cost_evidence_digest: str) -> dict[str, Any]:
        """Record only the identity and digest of a successful Worker response."""
        if (not execution_id.startswith("wx:hc:")
                or not re.fullmatch(r"wrq_[a-f0-9]{32}", worker_request_id)
                or not re.fullmatch(r"[a-f0-9]{64}", output_digest)
                or not re.fullmatch(r"[a-f0-9]{64}", cost_evidence_digest)):
            return {"status": "rejected", "error": "Worker output evidence identity is invalid"}
        with self._database.session() as session:
            row = session.query(orm.WoExecutionLink).filter_by(
                id=execution_id, route="harness-cultivation").with_for_update().first()
            if row is None:
                return {"status": "rejected", "error": "durable cultivation claim is missing"}
            suffix = f"/worker/{worker_request_id}/{output_digest}/cost/{cost_evidence_digest}"
            if row.status == "worker_completed":
                return {"status": "duplicate" if row.external_ref.endswith(suffix)
                        else "conflict", "execution_id": execution_id}
            if row.status not in {"running", "outcome_unresolved"}:
                return {"status": "rejected", "error": "cultivation claim is not dispatchable"}
            if row.status == "outcome_unresolved" and not any(
                    row.external_ref.endswith(f"/outcome-unresolved/{stage}")
                    for stage in ("worker_dispatch", "worker_response")):
                return {"status": "rejected", "error": "unresolved claim marker is malformed"}
            row.external_ref += suffix
            row.status = "worker_completed"
            row.finished_at = now_iso()
        return {"status": "recorded", "execution_id": execution_id}

    def mark_harness_worker_outcome_unresolved(self, *, execution_id: str,
                                               stage: str) -> dict[str, Any]:
        """Close an interrupted Worker handoff without releasing its reservation.

        This terminal marker is for ambiguous dispatch/response loss only. It
        records no private prompt or output and deliberately does not enable a
        retry; a separate recovery mechanism would be needed to resume work.
        """
        if (not isinstance(execution_id, str) or not execution_id.startswith("wx:hc:")
                or not isinstance(stage, str)
                or stage not in {"worker_dispatch", "worker_response"}):
            return {"status": "rejected", "error": "unresolved outcome identity or stage is invalid"}
        with self._database.session() as session:
            row = session.query(orm.WoExecutionLink).filter_by(
                id=execution_id, route="harness-cultivation").with_for_update().first()
            if row is None:
                return {"status": "rejected", "error": "durable cultivation claim is missing"}
            if row.status == "outcome_unresolved":
                suffix = f"/outcome-unresolved/{stage}"
                return {"status": "duplicate" if row.external_ref.endswith(suffix)
                        else "conflict", "execution_id": execution_id}
            if row.status != "running":
                return {"status": "rejected", "error": "cultivation outcome is already recorded"}
            row.external_ref = (row.external_ref + f"/outcome-unresolved/{stage}")[:300]
            row.status = "outcome_unresolved"
            row.finished_at = now_iso()
        return {"status": "marked_unresolved", "execution_id": execution_id}

    def record_harness_worker_terminal_receipt(
            self, *, execution_id: str, receipt_record: dict[str, Any]) -> dict[str, Any]:
        """Persist a verified Worker receipt without settling or reopening work.

        Receipt admission is evidence-only. It never releases a reservation,
        changes the execution disposition, or grants retry authority.
        """
        if not isinstance(receipt_record, dict) or receipt_record.get("authenticity_verified") is not True:
            return {"status": "rejected", "error": "Worker receipt was not authenticated by the supported trust boundary"}
        receipt = receipt_record.get("receipt")
        digest = receipt_record.get("receipt_sha256")
        if (not isinstance(receipt, dict)
                or receipt.get("schema_version") != "worker.terminal-operation-receipt.v1"
                or not isinstance(digest, str)
                or not re.fullmatch(r"[a-f0-9]{64}", digest)
                or receipt.get("mission_execution_id") != execution_id
                or not execution_id.startswith("wx:hc:")
                or not re.fullmatch(r"wrq_[a-f0-9]{32}", str(receipt.get("worker_request_id", "")))
                or not isinstance(receipt.get("receipt_id"), str)
                or receipt.get("provider_dispatch_state") not in {"not_started", "started", "unknown"}
                or not isinstance(receipt.get("terminal_decision"), str)
                or not isinstance(receipt.get("operation_id"), str)
                or not isinstance(receipt.get("reservation_id"), str)
                or not isinstance(receipt.get("submission_id"), str)
                or not isinstance(receipt.get("correlation_id"), str)):
            return {"status": "rejected", "error": "Worker terminal receipt schema or identity is invalid"}
        if (receipt.get("provider_dispatch_state") == "not_started"
                and (receipt.get("provider_attempt_count") != 0
                     or receipt.get("provider_event_count") not in (0, None))):
            return {"status": "rejected", "error": "no-dispatch receipt contradicts attempt or event evidence"}
        key = f"harness.worker-terminal-receipt.v1:{execution_id}"
        with self._database.session() as session:
            execution = session.query(orm.WoExecutionLink).filter_by(
                id=execution_id, route="harness-cultivation").with_for_update().first()
            if execution is None or execution.envelope_id != receipt.get("work_envelope_id"):
                return {"status": "rejected", "error": "receipt does not bind the exact Mission execution and envelope"}
            budget_row = session.query(orm.Setting).filter_by(
                key=f"{HARNESS_BUDGET_SETTING_KEY}:{execution.proposal_id}").with_for_update().first()
            budget = budget_row.value if budget_row is not None else None
            reservations = budget.get("reservations") if isinstance(budget, dict) else None
            reservation = reservations.get(receipt.get("reservation_id")) if isinstance(reservations, dict) else None
            if (not isinstance(reservation, dict)
                    or reservation.get("state") not in {"claimed", "settled"}
                    or reservation.get("execution_id") != execution_id
                    or reservation.get("submission_id") != receipt.get("submission_id")
                    or reservation.get("correlation_id") != receipt.get("correlation_id")
                    or receipt.get("authorization_id") != execution.proposal_id
                    or receipt.get("operation_id") not in {execution.envelope_id, receipt.get("submission_id")}):
                return {"status": "rejected", "error": "receipt authorization or reservation correlation does not match the Mission claim"}
            event = {
                "schema_version": "mission.worker-terminal-receipt-record.v1",
                "execution_id": execution_id,
                "proposal_id": execution.proposal_id,
                "envelope_id": execution.envelope_id,
                "reservation_id": receipt["reservation_id"],
                "submission_id": receipt["submission_id"],
                "correlation_id": receipt["correlation_id"],
                "worker_request_id": receipt["worker_request_id"],
                "worker_execution_id": receipt.get("worker_execution_id"),
                "receipt_id": receipt["receipt_id"],
                "receipt_sha256": digest,
                "terminal_decision": receipt["terminal_decision"],
                "terminal_reason": receipt.get("terminal_reason"),
                "provider_dispatch_state": receipt["provider_dispatch_state"],
                "provider_attempt_count": receipt.get("provider_attempt_count"),
                "provider_event_count": receipt.get("provider_event_count"),
                "provider_billing_status": receipt.get("provider_billing_status", "unknown"),
                "provider_billed_cost_usd": None,
                "decided_at": receipt.get("decided_at"),
                "expires_at": receipt.get("expires_at"),
            }
            prior = session.query(orm.Setting).filter_by(key=key).with_for_update().first()
            if prior is not None:
                value = prior.value if isinstance(prior.value, dict) else {}
                old = value.get("receipt")
                if isinstance(old, dict) and old.get("receipt_sha256") == digest:
                    return {"status": "duplicate", "receipt_id": event["receipt_id"],
                            "receipt_sha256": digest}
                return {"status": "conflict", "error": "a different terminal receipt is already recorded"}
            session.add(orm.Setting(key=key, value={"receipt": event}, updated_at=now_iso()))
        return {"status": "recorded", "receipt_id": event["receipt_id"],
                "receipt_sha256": digest}

    def reconcile_harness_preprovider_block_and_create_successor(
            self, *, proposal_id: str, envelope_id: str,
            execution_id: str, reservation_id: str, submission_id: str,
            worker_request_id: str, worker_result: dict[str, Any],
            worker_result_sha256: str, successor_submission_id: str,
            successor_correlation_id: str, expires_at: str,
            authorization_ref: str) -> dict[str, Any]:
        """Record one correlated no-provider block and append one bounded successor."""
        expected_request = "wrq_cc9cc1c1d6d046629a5b2a8549498f4d"
        expected_worker_execution = "e9ef2069-c7c3-4d7e-af0b-8aab4cfd320a"
        if (authorization_ref != "65-HARNESS-02B-POLICY-INTEGRATION-AUTHORIZATION.md"
                or execution_id != "wx:hc:d58599df092bc67ce3530f71b608f622"
                or worker_request_id != expected_request
                or not re.fullmatch(r"[a-f0-9]{64}", worker_result_sha256)
                or not re.fullmatch(r"[A-Za-z0-9._:-]{1,160}", successor_submission_id)
                or not re.fullmatch(r"[A-Za-z0-9._:-]{1,160}", successor_correlation_id)):
            return {"status": "rejected", "error": "policy-block reconciliation identity or authority is invalid"}
        try:
            expiry = datetime.fromisoformat(expires_at.replace("Z", "+00:00"))
        except (AttributeError, TypeError, ValueError):
            return {"status": "rejected", "error": "successor reservation expiry is invalid"}
        if expiry.tzinfo is None or expiry <= datetime.now(timezone.utc):
            return {"status": "rejected", "error": "successor reservation expiry must be in the future"}
        model = worker_result.get("model_execution") if isinstance(worker_result, dict) else None
        requested = model.get("requested") if isinstance(model, dict) else None
        if (worker_result.get("schema") != "worker.work-result.v1"
                or worker_result.get("request_id") != expected_request
                or worker_result.get("status") != "BLOCKED"
                or worker_result.get("error") != "independence_unavailable"
                or not isinstance(model, dict)
                or model.get("execution_id") != expected_worker_execution
                or model.get("status") != "BLOCKED"
                or model.get("execution_state") != "NOT_STARTED_POLICY_BLOCKED"
                or model.get("attempts") != [] or model.get("provider_events") != []
                or not isinstance(requested, dict)
                or requested.get("route") != "default_luna_go"
                or requested.get("policy") != "harness.cultivation.evaluator"):
            return {"status": "rejected", "error": "Worker evidence does not prove the exact correlated pre-provider policy block"}
        event = {
            "schema_version": "harness.worker-policy-block.v1",
            "event_id": "hpb_" + hashlib.sha256(json.dumps(
                [execution_id, worker_request_id, worker_result_sha256, authorization_ref],
                separators=(",", ":")).encode()).hexdigest()[:24],
            "event_type": "confirmed_pre_provider_policy_block",
            "proposal_id": proposal_id, "envelope_id": envelope_id,
            "execution_id": execution_id, "reservation_id": reservation_id,
            "submission_id": submission_id, "worker_request_id": worker_request_id,
            "worker_execution_id": expected_worker_execution,
            "worker_result_sha256": worker_result_sha256,
            "worker_execution_state": "NOT_STARTED_POLICY_BLOCKED",
            "provider_attempts": 0, "provider_events": 0,
            "provider_billing_status": "unknown", "provider_billed_cost_usd": None,
            "authority_ref": authorization_ref,
        }
        key = f"harness.cultivation.worker-policy-block.v1:{execution_id}"
        successor_id = "hres_" + hashlib.sha256(
            f"{proposal_id}:{execution_id}:{successor_submission_id}".encode()).hexdigest()[:24]
        with self._database.session() as session:
            history = session.query(orm.Setting).filter_by(key=key).with_for_update().first()
            if history is not None:
                prior = history.value if isinstance(history.value, dict) else {}
                if prior.get("event") == event:
                    return {"status": "duplicate", "event": event,
                            "successor_reservation_id": prior.get("successor_reservation_id")}
                return {"status": "conflict", "error": "a different policy-block reconciliation already exists"}
            budget_row = session.query(orm.Setting).filter_by(
                key=f"{HARNESS_BUDGET_SETTING_KEY}:{proposal_id}").with_for_update().first()
            execution = session.query(orm.WoExecutionLink).filter_by(
                id=execution_id, route="harness-cultivation").with_for_update().first()
            budget = budget_row.value if budget_row is not None else None
            reservations = budget.get("reservations") if isinstance(budget, dict) else None
            original = reservations.get(reservation_id) if isinstance(reservations, dict) else None
            binding_errors = []
            if not isinstance(reservations, dict) or not isinstance(original, dict):
                binding_errors.append("reservation_missing")
            else:
                for field, expected_value in {
                    "route": "default_luna_go", "operation_kind": "route_probe",
                    "submission_id": submission_id, "state": "claimed",
                    "execution_id": execution_id, "reserved_usd": 0.5,
                }.items():
                    if original.get(field) != expected_value:
                        binding_errors.append(f"reservation_{field}_mismatch")
            if not isinstance(execution, orm.WoExecutionLink):
                binding_errors.append("execution_missing")
            else:
                if execution.proposal_id != proposal_id:
                    binding_errors.append("execution_proposal_mismatch")
                if execution.envelope_id != envelope_id:
                    binding_errors.append("execution_envelope_mismatch")
                if execution.status != "outcome_unresolved":
                    binding_errors.append("execution_not_unresolved")
                if not execution.external_ref.endswith("/outcome-unresolved/worker_response"):
                    binding_errors.append("execution_unresolved_stage_mismatch")
            if binding_errors:
                return {"status": "rejected", "error": "exact claimed Luna operation is not bound to the recorded unresolved event",
                        "blockers": binding_errors}
            active = sum(float(item.get("reserved_usd", 0)) for item in reservations.values()
                         if isinstance(item, dict) and item.get("state") in {"reserved", "claimed"})
            if active - float(original["reserved_usd"]) + 0.5 + float(budget.get("settled_allowance_usd", 0)) > 3.0:
                return {"status": "rejected", "error": "successor would exceed the $3 logical-operation allocation"}
            released = {**original, "state": "released",
                        "release_reason": "confirmed_pre_provider_policy_block",
                        "release_evidence_sha256": worker_result_sha256,
                        "release_authority": authorization_ref,
                        "released_at": now_iso()}
            successor = {
                "operation_kind": "route_probe_successor", "route": "default_luna_go",
                "policy": "harness.cultivation.evaluator",
                "submission_id": successor_submission_id,
                "correlation_id": successor_correlation_id,
                "estimated_cost_usd": 0.5, "reserved_usd": 0.5,
                "authorization_id": proposal_id, "revoked": False,
                "state": "reserved", "expires_at": expiry.astimezone(timezone.utc).isoformat(),
                "successor_of": reservation_id,
                "blocked_execution_id": execution_id,
                "authority_ref": authorization_ref,
            }
            reservations = {**reservations, reservation_id: released,
                            successor_id: successor}
            if sum(float(item.get("reserved_usd", 0)) for item in reservations.values()
                   if isinstance(item, dict) and item.get("state") in {"reserved", "claimed"}) + float(budget.get("settled_allowance_usd", 0)) > 5.0:
                return {"status": "rejected", "error": "successor would exceed the $5 investigation ceiling"}
            budget_row.value = {**budget, "reservations": reservations}
            budget_row.updated_at = now_iso()
            execution.status = "policy_blocked_pre_provider"
            execution.external_ref += f"/policy-block/{worker_result_sha256}"
            execution.finished_at = now_iso()
            session.add(orm.Setting(key=key, value={
                "schema_version": "harness.worker-policy-block-ledger.v1",
                "event": event, "events": [event],
                "successor_reservation_id": successor_id,
            }, updated_at=now_iso()))
        return {"status": "reconciled", "event": event,
                "released_reservation_id": reservation_id,
                "successor_reservation_id": successor_id,
                "submission_id": successor_submission_id,
                "correlation_id": successor_correlation_id}

    def settle_harness_cultivation_reservation(
            self, *, proposal_id: str, reservation_id: str, submission_id: str,
            allowance_equivalent_cost_usd: float, cost_basis: str,
            execution_id: str, worker_request_id: str, output_digest: str,
            cost_evidence_digest: str,
            actual_billed_cost_usd: float | None = None,
            provider_billing_status: str = "unknown") -> dict[str, Any]:
        """Settle a claimed application-side reservation without inventing invoice data."""
        if (isinstance(allowance_equivalent_cost_usd, bool)
                or not isinstance(allowance_equivalent_cost_usd, (int, float))
                or not math.isfinite(allowance_equivalent_cost_usd)
                or allowance_equivalent_cost_usd < 0
                or cost_basis not in {"worker_allowance_equivalent_estimate",
                                      "worker_allowance_equivalent_range_high",
                                      "reserved_upper_bound_unknown"}):
            return {"status": "rejected", "error": "settlement estimate must be finite and non-negative"}
        if (provider_billing_status not in {"unknown", "observed"}
                or (provider_billing_status == "unknown" and actual_billed_cost_usd is not None)
                or (provider_billing_status == "observed" and actual_billed_cost_usd is None)
                or (actual_billed_cost_usd is not None
                    and (isinstance(actual_billed_cost_usd, bool)
                         or not isinstance(actual_billed_cost_usd, (int, float))
                         or not math.isfinite(actual_billed_cost_usd)
                         or actual_billed_cost_usd < 0))):
            return {"status": "rejected", "error": "provider billing evidence is invalid or mislabelled"}
        key = f"{HARNESS_BUDGET_SETTING_KEY}:{proposal_id}"
        with self._database.session() as session:
            row = session.query(orm.Setting).filter_by(key=key).with_for_update().first()
            if row is None or not isinstance(row.value, dict):
                return {"status": "rejected", "error": "persistent HARNESS investigation budget is missing"}
            budget = row.value
            reservations = budget.get("reservations")
            item = reservations.get(reservation_id) if isinstance(reservations, dict) else None
            execution = session.query(orm.WoExecutionLink).filter_by(
                id=execution_id, route="harness-cultivation").with_for_update().first()
            expected_suffix = f"/worker/{worker_request_id}/{output_digest}/cost/{cost_evidence_digest}"
            if (budget.get("schema_version") != "harness.cultivation-budget.v1"
                    or budget.get("investigation_id") != proposal_id
                    or not isinstance(item, dict)
                    or item.get("submission_id") != submission_id
                    or item.get("execution_id") != execution_id
                    or item.get("authorization_id") != proposal_id
                    or not isinstance(execution, orm.WoExecutionLink)
                    or execution.proposal_id != proposal_id
                    or execution.status not in {"worker_completed", "settled"}
                    or not execution.external_ref.endswith(expected_suffix)
                    or not re.fullmatch(r"[a-f0-9]{64}", output_digest)
                    or not re.fullmatch(r"[a-f0-9]{64}", cost_evidence_digest)):
                return {"status": "rejected", "error": "reservation does not bind this investigation and submission"}
            if item.get("state") == "settled":
                same = (item.get("settled_allowance_equivalent_usd") == allowance_equivalent_cost_usd
                        and item.get("cost_basis") == cost_basis
                        and item.get("actual_billed_cost_usd") == actual_billed_cost_usd
                        and item.get("provider_billing_status") == provider_billing_status)
                return {"status": "duplicate" if same else "conflict",
                        "error": None if same else "reservation was already settled with different evidence"}
            reserved = item.get("reserved_usd")
            settled = budget.get("settled_allowance_usd")
            ceiling = budget.get("ceiling_usd")
            if (item.get("state") != "claimed"
                    or isinstance(reserved, bool) or not isinstance(reserved, (int, float))
                    or not math.isfinite(reserved) or allowance_equivalent_cost_usd > reserved
                    or isinstance(settled, bool) or not isinstance(settled, (int, float))
                    or not math.isfinite(settled)
                    or isinstance(ceiling, bool) or not isinstance(ceiling, (int, float))
                    or not math.isfinite(ceiling) or ceiling != 5.0):
                return {"status": "rejected", "error": "settlement exceeds or does not match the claimed reservation"}
            other_active = 0.0
            for other_id, other in reservations.items():
                if other_id == reservation_id:
                    continue
                if not isinstance(other, dict):
                    return {"status": "rejected", "error": "HARNESS reservation entry is malformed"}
                if other.get("state") in {"reserved", "claimed"}:
                    amount = other.get("reserved_usd")
                    if (isinstance(amount, bool) or not isinstance(amount, (int, float))
                            or not math.isfinite(amount) or amount < 0):
                        return {"status": "rejected", "error": "active reservation amount is invalid"}
                    other_active += amount
            if settled + allowance_equivalent_cost_usd + other_active > budget.get("ceiling_usd", 0):
                return {"status": "rejected", "error": "settled investigation total would exceed $5.00"}
            item = {**item, "state": "settled",
                    "settled_allowance_equivalent_usd": allowance_equivalent_cost_usd,
                    "cost_basis": cost_basis,
                    "cost_evidence_sha256": cost_evidence_digest,
                    "actual_billed_cost_usd": actual_billed_cost_usd,
                    "provider_billing_status": provider_billing_status,
                    "settled_at": now_iso()}
            reservation_values = {**reservations, reservation_id: item}
            settled_items = [value for value in reservation_values.values()
                             if isinstance(value, dict) and value.get("state") == "settled"]
            billing_complete = (all(value.get("state") in {"settled", "released"}
                                    for value in reservation_values.values()
                                    if isinstance(value, dict))
                                and all(value.get("provider_billing_status") == "observed"
                                        and value.get("actual_billed_cost_usd") is not None
                                        for value in settled_items))
            actual_total = (sum(float(value["actual_billed_cost_usd"])
                                for value in settled_items) if billing_complete else None)
            row.value = {**budget,
                         "settled_allowance_usd": settled + allowance_equivalent_cost_usd,
                         "provider_billing_status": "observed" if billing_complete else "unknown",
                         "actual_billed_cost_usd": actual_total,
                         "reservations": reservation_values}
            row.updated_at = now_iso()
            execution.status = "settled"
        return {"status": "settled", "allowance_equivalent_cost_usd": allowance_equivalent_cost_usd,
                "actual_billed_cost_usd": actual_billed_cost_usd,
                "provider_billing_status": provider_billing_status}

    def record_harness_worker_reconciliation_event(
            self, *, execution_id: str, proposal_id: str, envelope_id: str,
            reservation_id: str, submission_id: str, worker_request_id: str,
            worker_execution_id: str, usage_call_id: str,
            route: str,
            output_sha256: str, cost_evidence_sha256: str,
            worker_result_sha256: str, usage_record_sha256: str,
            authorization_ref: str) -> dict[str, Any]:
        """Append a distinct event after supported recovery and settlement.

        The original unresolved marker remains in the Work Outcome external
        reference. This append-only evidence record captures the later
        reconciliation authority and the exact Worker artifacts that were
        validated by the caller; it cannot itself qualify a route.
        """
        ids = (execution_id, proposal_id, envelope_id, reservation_id,
               submission_id, worker_request_id, worker_execution_id,
               usage_call_id, route)
        if (not all(isinstance(value, str) and value for value in ids)
                or not execution_id.startswith("wx:hc:")
                or not re.fullmatch(r"wrq_[a-f0-9]{32}", worker_request_id)
                or not re.fullmatch(r"[a-f0-9-]{36}", worker_execution_id)
                or not re.fullmatch(r"clc_[a-f0-9]{12}", usage_call_id)
                or any(not re.fullmatch(r"[a-f0-9]{64}", value) for value in (
                    output_sha256, cost_evidence_sha256,
                    worker_result_sha256, usage_record_sha256))
                or authorization_ref != "57-HARNESS-02B-CONTRACT-CORRECTION-RECOVERY-AUTHORIZATION.md"):
            return {"status": "rejected", "error": "reconciliation evidence or authority identity is invalid"}
        event = {
            "schema_version": "harness.worker-reconciliation-event.v1",
            "event_id": "hrec_" + hashlib.sha256(json.dumps(
                [execution_id, worker_request_id, worker_execution_id,
                 output_sha256, cost_evidence_sha256, worker_result_sha256,
                 usage_record_sha256, authorization_ref],
                separators=(",", ":")).encode("utf-8")).hexdigest()[:24],
            "event_type": "original_worker_result_reconciled_without_redispatch",
            "execution_id": execution_id, "proposal_id": proposal_id,
            "envelope_id": envelope_id, "reservation_id": reservation_id,
            "submission_id": submission_id, "worker_request_id": worker_request_id,
            "worker_execution_id": worker_execution_id, "usage_call_id": usage_call_id,
            "route": route,
            "output_sha256": output_sha256,
            "cost_evidence_sha256": cost_evidence_sha256,
            "worker_result_sha256": worker_result_sha256,
            "usage_record_sha256": usage_record_sha256,
            "authority_ref": authorization_ref,
            "provider_billing_status": "unknown",
            "provider_billed_cost_usd": None,
            "route_qualification": "not_established",
            "redispatched": False,
        }
        key = f"harness.cultivation.worker-reconciliation.v1:{execution_id}"
        with self._database.session() as session:
            row = session.query(orm.WoExecutionLink).filter_by(
                id=execution_id, route="harness-cultivation").with_for_update().first()
            budget_row = session.query(orm.Setting).filter_by(
                key=f"{HARNESS_BUDGET_SETTING_KEY}:{proposal_id}").with_for_update().first()
            history = session.query(orm.Setting).filter_by(key=key).with_for_update().first()
            if history is not None:
                prior = history.value
                if isinstance(prior, dict) and prior.get("event") == event:
                    return {"status": "duplicate", "event": event}
                return {"status": "conflict", "error": "a different reconciliation event already exists"}
            budget = budget_row.value if budget_row is not None else None
            reservations = budget.get("reservations") if isinstance(budget, dict) else None
            reservation = reservations.get(reservation_id) if isinstance(reservations, dict) else None
            expected_suffix = (f"/worker/{worker_request_id}/{output_sha256}"
                               f"/cost/{cost_evidence_sha256}")
            if (not isinstance(row, orm.WoExecutionLink)
                    or row.proposal_id != proposal_id or row.envelope_id != envelope_id
                    or row.model != route or row.status != "settled"
                    or "/outcome-unresolved/worker_response" not in row.external_ref
                    or not row.external_ref.endswith(expected_suffix)
                    or not isinstance(reservation, dict)
                    or reservation.get("operation_kind") != "route_probe"
                    or reservation.get("route") != route
                    or reservation.get("submission_id") != submission_id
                    or reservation.get("execution_id") != execution_id
                    or reservation.get("state") != "settled"
                    or reservation.get("provider_billing_status") != "unknown"
                    or reservation.get("actual_billed_cost_usd") is not None):
                return {"status": "rejected", "error": "settled Work Outcome and reservation do not match recovered evidence"}
            session.add(orm.Setting(key=key, value={
                "schema_version": "harness.worker-reconciliation.v1",
                "event": event, "events": [event],
            }, updated_at=now_iso()))
        return {"status": "recorded", "event": event}

    def _session_exists(self, session_id: str) -> bool:
        if not self._opencode_db_path:
            return False
        try:
            from mission_control.work_observation import opencode_adapter as oa
            st = oa.status(self._opencode_db_path)
            if not st.available:
                return False
            conn = oa._connect_ro(self._opencode_db_path)
            try:
                row = conn.execute(
                    "SELECT id FROM session_v2 WHERE id=? "
                    "LIMIT 1", (session_id,)).fetchone()
                return row is not None
            finally:
                conn.close()
        except Exception:
            return False

    def _git_object_exists(self, env: Any, sha: str) -> bool:
        if not sha or len(sha) < 7 or any(
                c not in "0123456789abcdef" for c in sha.lower()):
            return False
        with self._database.session() as session:
            repos = {r.repo_uid: r.path for r in session.query(
                orm.GitRepository).all()}
        for uid in _jl(env.repositories):
            path = repos.get(uid)
            if not path:
                continue
            try:
                from mission_control.git.history import run_git as _rg
                proc = _rg(path, ["cat-file", "-e", sha], timeout=15.0)
                if proc is not None and proc.returncode == 0:
                    return True
            except Exception:
                continue
        return False

    # -- reads ------------------------------------------------------------------
    def list_envelopes(self, *,
                       episode_id: str | None = None,
                       limit: int = 100) -> list[dict[str, Any]]:
        with self._database.session() as session:
            q = session.query(orm.WoWorkEnvelope).order_by(
                orm.WoWorkEnvelope.created_at.desc())
            if episode_id:
                q = q.filter(orm.WoWorkEnvelope.episode_id == episode_id)
            return [{"id": r.id, "episode_id": r.episode_id,
                     "schema_version": r.schema_version,
                     "programme_id": r.programme_id, "stage_id": r.stage_id,
                     "objective_ref": r.objective_ref,
                     "requirement_refs": _jl(r.requirement_refs),
                     "repositories": _jl(r.repositories),
                     "commission_digest": r.commission_digest,
                     "authorization_ref": r.authorization_ref,
                     "acceptance_policy_ref": r.acceptance_policy_ref,
                     "parent_work_id": r.parent_work_id,
                     "originating_findings": _jl(r.originating_findings),
                     "version": r.version, "status": r.status,
                     "supersedes": r.supersedes}
                    for r in q.limit(max(1, min(limit, 500))).all()]

    def envelope_size_bytes(self, envelope_id: str) -> dict[str, Any]:
        """Context-overhead probe (§9/§26): the envelope carries metadata
        only; report its serialized size to prove it."""
        import json as _json
        rows = [r for r in self.list_envelopes(limit=500)
                if r["id"] == envelope_id]
        if not rows:
            return {"status": "unknown_envelope"}
        blob = _json.dumps(rows[0], sort_keys=True)
        return {"status": "completed", "envelope_id": envelope_id,
                "bytes": len(blob.encode()),
                "carries_conversation": False,
                "carries_evidence_packets": False}
