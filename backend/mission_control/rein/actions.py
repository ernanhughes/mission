"""Versioned pending-only REIN action proposal store (REIN-UI-02).

Why a separate store: the existing governs inspected capabilities
(``/api/praxis/proposals``), Inspect opportunities in the consumer snapshot
(``/api/inspect/opportunities/{id}/proposal-draft``), and Work
findings/episodes (``wo_proposals``). A REIN attention or portfolio finding
has none of those bindings. Reusing any of them would invent a capability,
acceptance source, or Work episode. This store binds only the REIN source
record, snapshot digest, and repository revision.

Pending is not approval. Statuses are pending, deferred, rejected; there is no
approved, queued, running, or executed state and no dispatch code path.
"""
from __future__ import annotations

import hashlib
import uuid
from typing import Any

from sqlalchemy.exc import IntegrityError

from mission_control import models as orm
from mission_control.persistence.db import Database, now_iso

CONTRACT = "rein-action-proposal-v1"
SOURCE_KINDS = {"attention", "portfolio", "opportunity", "capability", "research"}
CATEGORIES = {
    "INVESTIGATE",
    "REPAIR",
    "VERIFY",
    "REASSESS",
    "REVIEW",
    "REPRODUCE",
    "INTEGRATE",
    "EXPERIMENT",
    "IMPROVE",
    "REQUEST_APPROVAL",
    "DEFER",
    "NO_ACTION",
}
STATUSES = {"pending", "deferred", "rejected"}
TRANSITIONS = {
    "pending": {"deferred", "rejected"},
    "deferred": {"pending", "rejected"},
    "rejected": set(),
}


def _clip(value: Any, limit: int) -> str:
    return str(value or "").strip()[:limit]


def _clip_list(value: Any, *, limit: int = 30, length: int = 1000) -> list[str]:
    if not isinstance(value, list):
        return []
    out: list[str] = []
    for item in value[:limit]:
        text = _clip(item, length)
        if text:
            out.append(text)
    return out


def dedupe_key_for(source_kind: str, source_finding_id: str, digest: str, category: str) -> str:
    return hashlib.sha256(
        f"{source_kind}|{source_finding_id}|{digest}|{category}".encode("utf-8")
    ).hexdigest()[:24]


def action_id_for(source_kind: str, source_finding_id: str, digest: str, category: str) -> str:
    return f"rein-action-{dedupe_key_for(source_kind, source_finding_id, digest, category)[:16]}"


def _head_matches(left: str, right: str) -> bool:
    if not left or not right:
        return False
    return left.startswith(right) or right.startswith(left)


class ActionService:
    def __init__(
        self,
        database: Database,
        *,
        snapshot: dict[str, Any],
        refresh: dict[str, Any] | None,
        source_states: dict[tuple[str, str], str],
    ) -> None:
        self._database = database
        self._snapshot = snapshot
        self._refresh = refresh or {}
        self._source_states = source_states

    # -- stale evaluation --------------------------------------------------
    def _stale(self, row: orm.ReinActionProposal) -> dict[str, Any]:
        reasons: list[str] = []
        current_digest = str(self._snapshot.get("digest") or "")
        if current_digest and row.source_snapshot_digest != current_digest:
            reasons.append(
                "Assessment snapshot digest changed "
                f"({row.source_snapshot_digest} -> {current_digest})."
            )
        current_state = self._source_states.get((row.source_kind, row.source_finding_id))
        if current_state is None:
            reasons.append("Source finding is no longer present in the current read-only source.")
        elif row.source_state and current_state != row.source_state:
            reasons.append(
                f"Source state changed ({row.source_state} -> {current_state}); re-read the evidence."
            )
        current_revision = ""
        for item in self._refresh.get("repos", []) if isinstance(self._refresh.get("repos"), list) else []:
            if isinstance(item, dict) and item.get("repo") == row.repository:
                current_revision = str(item.get("head") or "")
                break
        if row.repository and row.revision and current_revision and not _head_matches(row.revision, current_revision):
            reasons.append(
                f"Repository revision changed ({row.revision} -> {current_revision}); "
                "the recorded evidence may not describe the current tree."
            )
        refresh_observed = str(self._refresh.get("observed_at") or "")
        if (
            refresh_observed
            and row.source_snapshot_observed_at
            and refresh_observed > row.source_snapshot_observed_at
        ):
            reasons.append(
                f"A later read-only observation ({refresh_observed}) exists than the source assessment "
                f"({row.source_snapshot_observed_at}); re-read before acting."
            )
        return {
            "stale": bool(reasons),
            "reasons": reasons,
            "current_digest": current_digest,
            "current_revision": current_revision or row.revision,
            "latest_refresh_observed_at": str(self._refresh.get("observed_at") or ""),
        }

    def _read(self, row: orm.ReinActionProposal) -> dict[str, Any]:
        stale = self._stale(row)
        return {
            "id": row.id,
            "schema_version": row.schema_version,
            "source_kind": row.source_kind,
            "source_finding_id": row.source_finding_id,
            "source_snapshot_digest": row.source_snapshot_digest,
            "source_snapshot_observed_at": row.source_snapshot_observed_at,
            "source_snapshot_source": row.source_snapshot_source,
            "source_state": row.source_state,
            "repository": row.repository,
            "revision": row.revision,
            "category": row.category,
            "title": row.title,
            "description": row.description,
            "evidence": list(row.evidence or []),
            "engineering_prompt": row.engineering_prompt,
            "dependencies": list(row.dependencies or []),
            "blockers": list(row.blockers or []),
            "required_permissions": list(row.required_permissions or []),
            "expected_outcome": row.expected_outcome,
            "acceptance_criteria": list(row.acceptance_criteria or []),
            "status": row.status,
            "status_actor": row.status_actor,
            "status_reason": row.status_reason,
            "status_changed_at": row.status_changed_at,
            "created_by": row.created_by,
            "created_at": row.created_at,
            "updated_at": row.updated_at,
            "approval": {
                "approved": False,
                "dispatchable": False,
                "note": "Pending retention is not approval and has no execution route.",
            },
            **stale,
        }

    # -- writes ------------------------------------------------------------
    def create(self, payload: dict[str, Any]) -> dict[str, Any]:
        source_kind = _clip(payload.get("source_kind"), 32).lower()
        source_id = _clip(payload.get("source_finding_id"), 300)
        digest = _clip(payload.get("source_snapshot_digest"), 128)
        category = _clip(payload.get("category"), 40).upper()
        title = _clip(payload.get("title"), 300)
        prompt = _clip(payload.get("engineering_prompt"), 40000)
        if source_kind not in SOURCE_KINDS:
            return {"status": "rejected", "error": "unknown source_kind"}
        if not source_id or not digest:
            return {"status": "rejected", "error": "source_finding_id and source_snapshot_digest are required"}
        if category not in CATEGORIES or category == "NO_ACTION":
            return {"status": "rejected", "error": "category must be an actionable REIN category"}
        if not title or not prompt:
            return {"status": "rejected", "error": "title and engineering_prompt are required"}
        dedupe = dedupe_key_for(source_kind, source_id, digest, category)
        action_id = f"rein-action-{dedupe[:16]}"
        now = now_iso()
        try:
            with self._database.session() as session:
                existing = session.get(orm.ReinActionProposal, action_id)
                if existing is not None:
                    return {
                        "status": "duplicate",
                        "action_id": existing.id,
                        "action": self._read(existing),
                    }
                row = orm.ReinActionProposal(
                    id=action_id,
                    dedupe_key=dedupe,
                    source_kind=source_kind,
                    source_finding_id=source_id,
                    source_snapshot_digest=digest,
                    source_snapshot_observed_at=_clip(payload.get("source_snapshot_observed_at"), 64),
                    source_snapshot_source=_clip(payload.get("source_snapshot_source"), 1000),
                    repository=_clip(payload.get("repository"), 160),
                    revision=_clip(payload.get("revision"), 64),
                    source_state=_clip(payload.get("source_state"), 160),
                    category=category,
                    title=title,
                    description=_clip(payload.get("description"), 8000),
                    evidence=_clip_list(payload.get("evidence")),
                    engineering_prompt=prompt,
                    dependencies=_clip_list(payload.get("dependencies")),
                    blockers=_clip_list(payload.get("blockers")),
                    required_permissions=_clip_list(payload.get("required_permissions")),
                    expected_outcome=_clip(payload.get("expected_outcome"), 4000),
                    acceptance_criteria=_clip_list(payload.get("acceptance_criteria")),
                    status="pending",
                    status_actor=_clip(payload.get("created_by"), 80) or "local-operator",
                    status_reason="created as pending; not approved",
                    status_changed_at=now,
                    created_by=_clip(payload.get("created_by"), 80) or "local-operator",
                    created_at=now,
                    updated_at=now,
                )
                session.add(row)
                session.flush()
                session.add(
                    orm.ReinActionEvent(
                        id=uuid.uuid4().hex[:16],
                        proposal_id=action_id,
                        from_status="",
                        to_status="pending",
                        actor=row.created_by,
                        reason="pending action created; no approval or execution",
                        created_at=now,
                    )
                )
        except IntegrityError:
            with self._database.session() as session:
                existing = session.get(orm.ReinActionProposal, action_id)
                if existing is not None:
                    return {
                        "status": "duplicate",
                        "action_id": existing.id,
                        "action": self._read(existing),
                    }
            return {"status": "rejected", "error": "duplicate key conflict"}
        return {"status": "completed", "action_id": action_id, "action": self._read(row)}

    def transition(
        self,
        action_id: str,
        *,
        to_status: str,
        actor: str,
        reason: str = "",
    ) -> dict[str, Any]:
        to_status = _clip(to_status, 20).lower()
        actor = _clip(actor, 80)
        reason = _clip(reason, 1000)
        if actor.lower() in {"", "system", "model"}:
            return {"status": "rejected", "error": "a human actor is required"}
        if to_status not in STATUSES:
            return {"status": "rejected", "error": "unsupported status"}
        if to_status == "rejected" and not reason:
            return {"status": "rejected", "error": "rejection requires a reason"}
        with self._database.session() as session:
            row = session.get(orm.ReinActionProposal, action_id)
            if row is None:
                return {"status": "unknown_action"}
            if to_status not in TRANSITIONS.get(row.status, set()):
                return {
                    "status": "rejected",
                    "error": f"transition {row.status} -> {to_status} not allowed",
                }
            previous = row.status
            now = now_iso()
            row.status = to_status
            row.status_actor = actor
            row.status_reason = reason
            row.status_changed_at = now
            row.updated_at = now
            session.add(
                orm.ReinActionEvent(
                    id=uuid.uuid4().hex[:16],
                    proposal_id=row.id,
                    from_status=previous,
                    to_status=to_status,
                    actor=actor,
                    reason=reason,
                    created_at=now,
                )
            )
        return {"status": "completed", "action": self._read(row)}

    # -- reads -------------------------------------------------------------
    def list(self, *, status: str | None = None, limit: int = 100) -> dict[str, Any]:
        with self._database.session() as session:
            query = session.query(orm.ReinActionProposal).order_by(
                orm.ReinActionProposal.created_at.desc()
            )
            if status:
                query = query.filter(orm.ReinActionProposal.status == status)
            rows = query.limit(max(1, min(limit, 500))).all()
            actions = [self._read(row) for row in rows]
        return {
            "available": True,
            "reason": "ok",
            "contract": CONTRACT,
            "items": actions,
            "total": len(actions),
            "counts": {
                "pending": sum(1 for item in actions if item["status"] == "pending"),
                "deferred": sum(1 for item in actions if item["status"] == "deferred"),
                "rejected": sum(1 for item in actions if item["status"] == "rejected"),
                "stale": sum(1 for item in actions if item["stale"]),
            },
            "restrictions": {
                "approval_states": False,
                "dispatch": False,
                "repository_writes": False,
                "model_calls": False,
                "commands_executed": False,
                "note": "Pending is not approval. This store cannot execute, dispatch, or write a target.",
            },
        }

    def get(self, action_id: str) -> dict[str, Any] | None:
        with self._database.session() as session:
            row = session.get(orm.ReinActionProposal, action_id)
            if row is None:
                return None
            events = (
                session.query(orm.ReinActionEvent)
                .filter(orm.ReinActionEvent.proposal_id == action_id)
                .order_by(orm.ReinActionEvent.created_at)
                .all()
            )
        action = self._read(row)
        action["events"] = [
            {
                "from": event.from_status,
                "to": event.to_status,
                "actor": event.actor,
                "reason": event.reason,
                "at": event.created_at,
            }
            for event in events
        ]
        return action
