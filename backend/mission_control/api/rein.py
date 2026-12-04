"""Read-only REIN integrity API plus governed pending-only action store.

GET-only for source evidence. The only writes are:
- POST /api/rein/refresh: records a bounded read-only HEAD observation receipt
  (never assessment, inventory, investigation, repair, model, or dispatch).
- POST/PATCH /api/rein/actions: stores pending engineering actions. Pending is
  not approval and has no execution route.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, Query, Request
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from mission_control.api.deps import get_session
from mission_control.core.errors import NotFound, ValidationProblem
from mission_control.rein.actions import ActionService
from mission_control.rein.catalogue import load_individual_records
from mission_control.rein.consumers import annotate_catalogue, load_consumer_evidence
from mission_control.rein.coverage import build_coverage
from mission_control.rein.dispatch import dispatch_status
from mission_control.rein.queue import build_queue
from mission_control.rein.refresh import load_status, run_refresh
from mission_control.rein.research import load_research_records

router = APIRouter(prefix="/api/rein", tags=["rein"])


class Available(BaseModel):
    available: bool = True
    reason: str = "ok"
    error: str | None = None


class ReinActionCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_kind: str
    source_finding_id: str
    source_snapshot_digest: str
    source_snapshot_observed_at: str = ""
    source_snapshot_source: str = ""
    repository: str = ""
    revision: str = ""
    source_state: str = ""
    category: str
    title: str
    description: str = ""
    evidence: list[str] = Field(default_factory=list)
    engineering_prompt: str
    dependencies: list[str] = Field(default_factory=list)
    blockers: list[str] = Field(default_factory=list)
    required_permissions: list[str] = Field(default_factory=list)
    expected_outcome: str = ""
    acceptance_criteria: list[str] = Field(default_factory=list)
    created_by: str = "local-operator"


class ReinActionTransition(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: str
    actor: str
    reason: str = ""


def _snapshot() -> dict:
    path = Path(__file__).resolve().parent.parent / "rein_data" / "rein_snapshot.json"
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        return {"unavailable": True, "error": str(exc)[:200]}


def _envelope(payload: dict) -> dict:
    snap = _snapshot()
    if snap.get("unavailable"):
        return {
            "available": False,
            "reason": "rein snapshot unavailable",
            "error": snap.get("error"),
            **{k: v for k, v in payload.items() if k in ("items", "total")},
        }
    return {
        "available": True,
        "reason": "ok",
        "contract": snap.get("contract"),
        "source": snap.get("source"),
        "digest": snap.get("digest"),
        "observed_at": snap.get("observed_at"),
        **payload,
    }


def _settings(request: Request):
    return request.app.state.settings


def _source_states(
    snapshot: dict[str, Any],
    catalogue: dict[str, Any],
    research: dict[str, Any],
) -> dict[tuple[str, str], str]:
    states: dict[tuple[str, str], str] = {}
    for item in snapshot.get("attention", []) if isinstance(snapshot.get("attention"), list) else []:
        if isinstance(item, dict) and item.get("id"):
            states[("attention", str(item["id"]))] = str(item.get("state") or "")
    for item in snapshot.get("portfolio", []) if isinstance(snapshot.get("portfolio"), list) else []:
        if isinstance(item, dict) and item.get("repo"):
            states[("portfolio", str(item["repo"]))] = str(item.get("verdict") or "")
    for item in catalogue.get("items", []) if isinstance(catalogue.get("items"), list) else []:
        if isinstance(item, dict) and item.get("id") and item.get("kind") in {"capability", "opportunity"}:
            states[(str(item["kind"]), str(item["id"]))] = str(item.get("status") or "")
            source_id = item.get("source_finding_id")
            if source_id and str(source_id) != str(item["id"]):
                states[(str(item["kind"]), str(source_id))] = str(item.get("status") or "")
    for item in research.get("items", []) if isinstance(research.get("items"), list) else []:
        if isinstance(item, dict) and item.get("id"):
            states[("research", str(item["id"]))] = str(item.get("disposition") or "")
    return states


def _latest_refresh(settings) -> dict[str, Any] | None:
    status = load_status(settings)
    latest = status.get("latest_success")
    return latest if isinstance(latest, dict) else None


def _proposal_index(session: Session) -> tuple[dict[str, list[dict]], dict[str, list[dict]], str | None]:
    by_goal: dict[str, list[dict]] = {}
    by_capability: dict[str, list[dict]] = {}
    try:
        from mission_control.praxis_proposals.models import PraxisProposal

        rows = session.query(PraxisProposal).order_by(PraxisProposal.updated_at.desc()).limit(1000).all()
    except Exception as exc:  # proposal refs are optional, never a reason to fail a read
        return {}, {}, f"existing proposal refs unavailable: {str(exc)[:160]}"
    for row in rows:
        ref = {
            "proposal_key": row.proposal_key,
            "status": row.status,
            "version": row.version,
            "approved": row.status in {"approved", "executing", "completed"},
        }
        goals = [str(row.goal_id or ""), str(row.goal_source or "")]
        for value in goals:
            if value:
                by_goal.setdefault(value, []).append(ref)
        for evidence in row.evidence_refs_json or []:
            text = str(evidence)
            for prefix in ("inspect:opportunity:", "inspect:repository:"):
                if prefix in text:
                    by_goal.setdefault(text.split(prefix, 1)[1], []).append(ref)
        for step in row.steps_json or []:
            if isinstance(step, dict) and step.get("capability_id"):
                by_capability.setdefault(str(step["capability_id"]), []).append(ref)
    return by_goal, by_capability, None


@router.get("/status")
def rein_status() -> dict:
    snap = _snapshot()
    if snap.get("unavailable"):
        return {
            "available": False,
            "reason": "rein snapshot unavailable",
            "error": snap.get("error"),
        }
    return _envelope({"counts": snap.get("counts", {})})


@router.get("/portfolio")
def rein_portfolio() -> dict:
    snap = _snapshot()
    if snap.get("unavailable"):
        return {
            "available": False,
            "reason": "rein snapshot unavailable",
            "error": snap.get("error"),
            "items": [],
            "total": 0,
        }
    items = snap.get("portfolio", [])
    return _envelope({"items": items, "total": len(items)})


@router.get("/investigations")
def rein_investigations() -> dict:
    snap = _snapshot()
    if snap.get("unavailable"):
        return {
            "available": False,
            "reason": "rein snapshot unavailable",
            "error": snap.get("error"),
            "items": [],
            "total": 0,
        }
    items = [p for p in snap.get("portfolio", []) if p.get("verdict") not in ("inventoried",)]
    return _envelope({"items": items, "total": len(items)})


@router.get("/operations")
def rein_operations() -> dict:
    snap = _snapshot()
    if snap.get("unavailable"):
        return {
            "available": False,
            "reason": "rein snapshot unavailable",
            "error": snap.get("error"),
            "items": [],
            "total": 0,
        }
    lanes = snap.get("lanes")
    if not isinstance(lanes, dict):
        lanes = {}
    workflows = snap.get("workflows", [])
    if not isinstance(workflows, list):
        workflows = []
    return _envelope(
        {
            "items": snap.get("attention", []),
            "total": len(snap.get("attention", [])),
            "lanes": lanes,
            "workflows": workflows,
        }
    )


# ------------------------------------------------------------------ refresh


@router.get("/refresh")
def rein_refresh_status(request: Request) -> dict:
    return load_status(_settings(request))


@router.post("/refresh")
def rein_refresh(request: Request) -> dict:
    return run_refresh(_settings(request))


# ------------------------------------------------------- coverage / consumers


@router.get("/coverage")
def rein_coverage(request: Request) -> dict:
    return build_coverage(_settings(request))


@router.get("/consumer-map")
def rein_consumer_map(request: Request) -> dict:
    return load_consumer_evidence(_settings(request))


@router.get("/integration-opportunities")
def rein_integration_opportunities(request: Request) -> dict:
    evidence = load_consumer_evidence(_settings(request))
    if not evidence.get("available"):
        return evidence
    return {
        "available": True,
        "reason": "ok",
        "contract": evidence.get("opportunity_contract"),
        "counts": evidence.get("opportunity_counts", {}),
        "items": evidence.get("integration_opportunities", []),
        "consumer_map_counts": evidence.get("counts", {}),
        "source": evidence.get("source", {}),
        "limitations": evidence.get("limitations", []),
    }


# -------------------------------------------------------- individual records


@router.get("/opportunities")
def rein_opportunities(
    request: Request,
    session: Session = Depends(get_session),
    kind: str | None = Query(default=None, max_length=32),
    repository: str | None = Query(default=None, max_length=160),
    status: str | None = Query(default=None, max_length=64),
    q: str | None = Query(default=None, max_length=200),
    limit: int = Query(default=100, ge=1, le=600),
    offset: int = Query(default=0, ge=0, le=10000),
) -> dict:
    data = load_individual_records(_settings(request))
    if not data.get("available"):
        return data
    evidence = load_consumer_evidence(_settings(request))
    data = annotate_catalogue(data, evidence)
    by_goal, by_capability, ref_error = _proposal_index(session)
    limitations = list(data.get("limitations") or [])
    if ref_error:
        limitations.append(ref_error)
    items = data.get("items", [])
    for item in items:
        if item["kind"] == "opportunity":
            refs = by_goal.get(item["id"], [])
        else:
            refs = by_capability.get(item["id"], [])
        # preserve stable order and remove duplicate keys
        unique = {ref["proposal_key"]: ref for ref in refs}
        item["proposal_refs"] = list(unique.values())[:20]
    filtered = []
    query = (q or "").strip().lower()
    for item in items:
        if kind and kind != "all" and item.get("kind") != kind:
            continue
        if repository and item.get("repository") != repository:
            continue
        if status and item.get("status") != status:
            continue
        if query:
            haystack = " ".join(
                str(item.get(key) or "")
                for key in ("id", "repository", "title", "description", "integration_gap", "status", "category")
            ).lower()
            if query not in haystack:
                continue
        filtered.append(item)
    paged = filtered[offset : offset + limit]
    return {
        **{key: value for key, value in data.items() if key not in {"items", "total", "limitations"}},
        "items": paged,
        "total": len(filtered),
        "all_total": data.get("total", len(items)),
        "offset": offset,
        "limit": limit,
        "integration_opportunities": (data.get("consumer_map") or {}).get(
            "integration_opportunities", []
        ),
        "limitations": limitations,
    }


@router.get("/research")
def rein_research(request: Request) -> dict:
    data = load_research_records(_settings(request))
    return data


# -------------------------------------------------------------------- queue


@router.get("/queue")
def rein_queue(
    request: Request,
    session: Session = Depends(get_session),
    limit: int = Query(default=200, ge=1, le=500),
) -> dict:
    settings = _settings(request)
    snap = _snapshot()
    if snap.get("unavailable"):
        return {
            "available": False,
            "reason": "rein snapshot unavailable",
            "error": snap.get("error"),
            "items": [],
            "total": 0,
        }
    catalogue = load_individual_records(settings)
    research = load_research_records(settings)
    refresh = _latest_refresh(settings)
    coverage = build_coverage(settings)
    consumer_evidence = load_consumer_evidence(settings)
    states = _source_states(snap, catalogue, research)
    service = ActionService(
        request.app.state.database,
        snapshot=snap,
        refresh=refresh,
        source_states=states,
    )
    actions = service.list(status=None, limit=500)
    queue = build_queue(
        snapshot=snap,
        catalogue=catalogue,
        research=research,
        pending_actions=actions.get("items", []),
        refresh=refresh,
        coverage=coverage,
        consumer_evidence=consumer_evidence,
    )
    queue["items"] = queue["items"][:limit]
    queue["limit"] = limit
    queue["source"] = {
        **(queue.get("source") or {}),
        "catalogue_available": catalogue.get("available"),
        "research_available": research.get("available"),
        "refresh_observed_at": (refresh or {}).get("observed_at"),
    }
    return queue


# ------------------------------------------------------------------ actions


def _action_service(request: Request, session: Session) -> ActionService:
    snap = _snapshot()
    catalogue = load_individual_records(_settings(request))
    research = load_research_records(_settings(request))
    return ActionService(
        request.app.state.database,
        snapshot=snap,
        refresh=_latest_refresh(_settings(request)),
        source_states=_source_states(snap, catalogue, research),
    )


@router.get("/actions")
def rein_actions(
    request: Request,
    status: str | None = Query(default=None, max_length=20),
    limit: int = Query(default=100, ge=1, le=500),
) -> dict:
    with request.app.state.database.session() as session:
        service = _action_service(request, session)
        data = service.list(status=status, limit=limit)
    snap = _snapshot()
    data["current_digest"] = snap.get("digest")
    data["current_observed_at"] = snap.get("observed_at")
    data["current_source"] = snap.get("source")
    return data


@router.post("/actions")
def rein_create_action(
    payload: ReinActionCreate,
    request: Request,
) -> dict:
    snap = _snapshot()
    if snap.get("unavailable"):
        raise ValidationProblem("REIN snapshot unavailable; cannot bind a pending action")
    if payload.source_snapshot_digest != snap.get("digest"):
        raise ValidationProblem(
            "source snapshot digest is not current; reload the source before saving "
            "(old evidence must not be retained as current)"
        )
    catalogue = load_individual_records(_settings(request))
    research = load_research_records(_settings(request))
    states = _source_states(snap, catalogue, research)
    current_state = states.get((payload.source_kind.lower(), payload.source_finding_id))
    if current_state is None:
        raise ValidationProblem("source finding is not present in the current REIN sources")
    if payload.source_state and payload.source_state != current_state:
        raise ValidationProblem(
            f"source state changed ({payload.source_state} -> {current_state}); reload before saving"
        )
    service = ActionService(
        request.app.state.database,
        snapshot=snap,
        refresh=_latest_refresh(_settings(request)),
        source_states=states,
    )
    result = service.create(payload.model_dump())
    if result.get("status") == "rejected":
        raise ValidationProblem(result.get("error") or "pending action rejected")
    return result


@router.get("/actions/{action_id}")
def rein_get_action(action_id: str, request: Request) -> dict:
    with request.app.state.database.session() as session:
        service = _action_service(request, session)
        action = service.get(action_id)
    if action is None:
        raise NotFound("REIN action not found")
    return {"available": True, "reason": "ok", "action": action}


@router.patch("/actions/{action_id}")
def rein_transition_action(
    action_id: str,
    payload: ReinActionTransition,
    request: Request,
) -> dict:
    with request.app.state.database.session() as session:
        service = _action_service(request, session)
        result = service.transition(
            action_id,
            to_status=payload.status,
            actor=payload.actor,
            reason=payload.reason,
        )
    if result.get("status") == "unknown_action":
        raise NotFound("REIN action not found")
    if result.get("status") == "rejected":
        raise ValidationProblem(result.get("error") or "transition rejected")
    return result


@router.get("/dispatch")
def rein_dispatch() -> dict:
    return dispatch_status()
