"""Mission-facing, bounded adapter for Worker's programmable harness.

Mission owns launch authorization and presentation. Worker owns catalogue,
strategy execution, runtime evidence, and the execution ledger. This adapter
does not retain a second copy of Worker execution history.
"""

from __future__ import annotations

import re
from ipaddress import ip_address
from pathlib import Path
from typing import Any, Literal
from urllib.parse import urlsplit

import httpx
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from mission_control import models as orm
from mission_control.api.deps import get_session
from mission_control.api.worker_runtime import _base_url
from mission_control.harness_book_purpose import (
    CANDIDATE_BINDINGS,
    candidate_scope_preflight,
    confirmed_harness_book_purpose,
    verify_registered_candidate_source,
)

router = APIRouter(prefix="/api/harness", tags=["harness"])
MAX_TIMEOUT_MS = 60_000
MAX_OUTPUT_TOKENS = 2_048
STRATEGY_IDS = {"direct.v1", "structured.v1", "corrective.v1", "adaptive.v1"}
IDENTIFIER = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/-]{0,127}$")
PROJECT_PROFILE_IDS = ("mission", "worker", "harness")


def _worker_base(request: Request) -> str:
    base = _base_url(request).rstrip("/")
    parsed = urlsplit(base)
    try:
        loopback = parsed.hostname == "localhost" or (parsed.hostname is not None and ip_address(parsed.hostname).is_loopback)
    except ValueError:
        loopback = False
    if parsed.scheme not in ("http", "https") or not loopback or parsed.username or parsed.password:
        raise HTTPException(503, detail="Harness integration permits a loopback Worker URL only")
    return base


class HarnessLaunch(BaseModel):
    model_config = ConfigDict(extra="forbid")

    episode_id: str = Field(min_length=1, max_length=160)
    objective_id: str = Field(min_length=1, max_length=160)
    strategy_id: Literal["direct.v1", "structured.v1", "corrective.v1", "adaptive.v1"]
    model_route: str = Field(min_length=1, max_length=128)
    policy: str = Field(min_length=1, max_length=128)
    normalization_policy: Literal["json-fence.v1"] | None = None
    timeout_ms: int = Field(default=30_000, ge=1, le=MAX_TIMEOUT_MS)
    max_output_tokens: int = Field(default=256, ge=1, le=MAX_OUTPUT_TOKENS)
    actor: str = Field(min_length=2, max_length=80)
    authorization_note: str = Field(min_length=8, max_length=200)
    submission_id: str = Field(min_length=8, max_length=80)
    project_key: str | None = Field(default=None, min_length=1, max_length=200)


class HarnessReservationOperation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    submission_id: str = Field(min_length=1, max_length=160)
    correlation_id: str = Field(min_length=1, max_length=160)
    operation_kind: Literal["route_probe", "generation", "evaluation"] | None = None
    route: Literal["default_deepseek_go", "default_luna_go"]
    policy: str = Field(min_length=1, max_length=128)
    estimated_cost_usd: float = Field(ge=0, allow_inf_nan=False)
    reserved_usd: float = Field(gt=0, allow_inf_nan=False)


class HarnessReservationProvisioning(BaseModel):
    """Provision only after the existing Work Outcome owner approval."""

    model_config = ConfigDict(extra="forbid")

    proposal_id: str = Field(min_length=1, max_length=160)
    envelope_id: str = Field(min_length=1, max_length=160)
    expires_at: str = Field(min_length=1, max_length=64)
    operations: list[HarnessReservationOperation] = Field(min_length=4, max_length=6)


async def _get(client: httpx.AsyncClient, base: str, path: str) -> Any:
    try:
        response = await client.get(f"{base}{path}")
    except httpx.TimeoutException as exc:
        raise HTTPException(504, detail="Worker request timed out; state is unknown") from exc
    except httpx.HTTPError as exc:
        raise HTTPException(503, detail=f"Worker is unavailable ({type(exc).__name__})") from exc
    if response.status_code != 200:
        if response.status_code == 404:
            raise HTTPException(404, detail="Worker execution or retained artifact was not found")
        raise HTTPException(503, detail=f"Worker returned HTTP {response.status_code}")
    try:
        return response.json()
    except ValueError as exc:
        raise HTTPException(502, detail="Worker returned invalid JSON") from exc


def _envelope_service(request: Request):
    service = getattr(request.app.state, "envelope_service", None)
    if service is None:
        raise HTTPException(503, detail="Work Outcome envelope service is unavailable")
    return service


def _canonical_project_key(value: str | None) -> str:
    """Legacy basename key for display/history compatibility only.

    Never use this value as a cultivation authorization identity. Callers must
    detect registered-project collisions before using it for historical reads.
    """
    return (value or "").replace("\\", "/").rstrip("/").rsplit("/", 1)[-1].strip().lower()


def _resolve_registered_project_id(value: str | None, project_ids: list[str]) -> tuple[str | None, bool]:
    """Resolve exact registered IDs first; report basename alias collisions."""
    if not value:
        return None, False
    exact = [project_id for project_id in project_ids if project_id == value]
    if exact:
        return exact[0], False
    key = _canonical_project_key(value)
    matches = [project_id for project_id in project_ids if _canonical_project_key(project_id) == key]
    if len(matches) > 1:
        return None, True
    return (matches[0], False) if matches else (None, False)


def _correlate_rows(request: Request, rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Verify Worker-supplied identity against Mission's pre-dispatch envelope."""
    database = getattr(request.app.state, "database", None)
    if database is None:
        return [{**row, "mission_correlation": {"status": "unavailable", "reason": "Mission database is unavailable"}} for row in rows]
    operation_ids = {row.get("operation_id") for row in rows if isinstance(row.get("operation_id"), str)}
    if not operation_ids:
        return [{**row, "mission_correlation": {"status": "unmatched", "reason": "No Mission operation ID"}} for row in rows]
    with database.session() as session:
        envelopes = {item.id: item for item in session.query(orm.WoWorkEnvelope).filter(orm.WoWorkEnvelope.id.in_(operation_ids)).all()}
        episode_ids = {item.episode_id for item in envelopes.values()}
        episodes = {item.id: item for item in session.query(orm.WoEpisode).filter(orm.WoEpisode.id.in_(episode_ids)).all()} if episode_ids else {}
    out: list[dict[str, Any]] = []
    for row in rows:
        envelope = envelopes.get(row.get("operation_id"))
        episode = episodes.get(envelope.episode_id) if envelope else None
        matches = bool(envelope and episode and row.get("episode_id") == envelope.episode_id
                       and row.get("task_id") == envelope.objective_ref)
        correlation: dict[str, Any] = {
            "status": "verified" if matches else "unmatched",
            "source": "mission_work_envelope" if matches else "none",
            "reason": "Worker identity matches Mission-authorized envelope" if matches else "Worker identity could not be matched to a Mission envelope",
        }
        if matches and envelope and episode:
            correlation.update({"envelope_id": envelope.id, "episode_id": envelope.episode_id,
                                "objective_id": envelope.objective_ref, "project_key": episode.project_key})
        out.append({**row, "mission_correlation": correlation})
    return out


def _project_profile(session: Session, project_id: str) -> dict[str, Any]:
    """Return a read-only, provenance-labelled profile for a governed project.

    Project descriptions are observations from Mission metadata, not owner
    intent. Only a confirmed SoftwareCharter is surfaced as authoritative
    purpose. Book profiles get an explicit candidate-only action policy.
    """
    project = session.get(orm.Project, project_id)
    if project is None:
        return {"project_id": project_id, "state": "unknown", "decision": {
            "allowed_effects": [], "canonical_source_mutation": False,
            "execution": "blocked", "reason": "Project is not registered in Mission."}}

    book = session.scalar(select(orm.Book).where(orm.Book.project_id == project_id))
    # SoftwareCharter is an application contract, not a book-purpose source.
    charter = None if book is not None else session.scalar(
        select(orm.SoftwareCharter)
        .where(orm.SoftwareCharter.project_id == project_id)
        .order_by(desc(orm.SoftwareCharter.revision))
    )
    repositories = session.execute(
        select(orm.Repository, orm.ProjectRepository.role)
        .join(orm.ProjectRepository, orm.ProjectRepository.repository_id == orm.Repository.id)
        .where(orm.ProjectRepository.project_id == project_id)
        .order_by(orm.ProjectRepository.role, orm.Repository.name)
    ).all()
    observed_repositories = [
        {"repository_id": repo.id, "name": repo.name, "role": role,
         "head": repo.commit_hash, "branch": repo.branch, "dirty": repo.dirty,
         "last_observed_at": repo.last_observed_at, "accessible": repo.accessible}
        for repo, role in repositories
    ]
    confirmed_charter = charter is not None and charter.status == "confirmed"
    intent = {
        "status": "confirmed" if confirmed_charter else "unknown",
        "source": f"software_charter:{charter.id}" if confirmed_charter else None,
        "revision": charter.revision if confirmed_charter else None,
        "purpose": charter.purpose if confirmed_charter else None,
        "constraints": list(charter.constraints or []) if confirmed_charter else [],
        "acceptance": list(charter.acceptance or []) if confirmed_charter else [],
        "non_goals": list(charter.non_goals or []) if confirmed_charter else [],
    }
    if book is not None and project_id == "harness":
        purpose = confirmed_harness_book_purpose()
        intent = {
            "status": purpose["status"],
            "authority": purpose["authority"],
            "source": purpose["source"],
            "confirmation_record": purpose["confirmation_record"],
            "revision": purpose["revision"],
            "purpose": purpose["purpose"],
            "educational_objectives": purpose["educational_objectives"],
            "engineering_relationship": purpose["engineering_relationship"],
            "editorial_principles": purpose["editorial_principles"],
            "quality_objective": purpose["quality_objective"],
            "non_goals": purpose["non_goals"],
            "cultivation_policy": purpose["cultivation_policy"],
        }
    base = {
        "project_id": project.id,
        "state": "observed",
        "identity": {"name": project.name, "kind": project.kind, "status": project.status},
        "intent": intent,
        "unconfirmed_metadata": {"description": project.description,
                                 "source": f"mission_project:{project.id}",
                                 "authority": "descriptive_metadata_not_owner_intent"},
        "observations": {"updated_at": project.updated_at,
                         "repositories": observed_repositories},
    }
    if book is not None:
        base["book"] = {"book_id": book.id, "title": book.title, "status": book.status,
                        "quality_review_state": book.quality_review_state,
                        "manuscript_configured": bool(book.manuscript_paths)}
        base["decision"] = {
            "allowed_effects": ["candidate_artifact"],
            "canonical_source_mutation": False,
            "execution": "blocked_pending_har02b_authorization",
            "reason": "Book work is candidate-only; live execution requires the separate HARNESS-02B gate.",
        }
    else:
        base["decision"] = {
            "allowed_effects": ["read_only_profile"],
            "canonical_source_mutation": False,
            "execution": "not_a_book_cultivation_target",
            "reason": "This application profile cannot be used as a book-cultivation target.",
        }
    return base


@router.get("/project-understanding")
def project_understanding(session: Session = Depends(get_session)) -> dict[str, Any]:
    """Read the three HARNESS profiles without reading manuscript content."""
    profiles = [_project_profile(session, project_id) for project_id in PROJECT_PROFILE_IDS]
    book_profile = next(row for row in profiles if row["project_id"] == "harness")
    # This deterministic gate makes project kind and ownership affect the
    # permitted action. Unknown book intent or profile never upgrades access.
    book_eligible = (book_profile.get("state") == "observed"
                     and book_profile.get("identity", {}).get("kind") == "book"
                     and book_profile.get("decision", {}).get("allowed_effects") == ["candidate_artifact"])
    return {
        "schema_version": "mission.harness-project-understanding.v1",
        "profiles": profiles,
        "cultivation_gate": {
            "project_id": "harness",
            "status": "preflight_only" if book_eligible else "blocked",
            "permitted_effect": "candidate_artifact" if book_eligible else None,
            "canonical_source_mutation": False,
            "live_execution": "requires_har02b_authorization",
            "intent_authoritative": book_profile.get("intent", {}).get("status") == "confirmed",
            "purpose_revision": book_profile.get("intent", {}).get("revision"),
        },
    }


class CultivationPreflightRequest(BaseModel):
    """Read-only validation of one fixed shortlist item; never dispatches."""

    model_config = ConfigDict(extra="forbid")

    candidate_id: Literal[
        "candidate-06-stale-base",
        "candidate-17-durable-journal",
        "candidate-27-route-admission",
    ]
    purpose_revision: str = Field(min_length=1, max_length=32)


class CultivationExecutionRequest(BaseModel):
    """Identity-only request; all source, approval and ports are server-owned."""

    model_config = ConfigDict(extra="forbid")

    candidate_id: Literal[
        "candidate-06-stale-base",
        "candidate-17-durable-journal",
        "candidate-27-route-admission",
    ]
    purpose_revision: str = Field(min_length=1, max_length=32)
    envelope_id: str = Field(min_length=8, max_length=128)
    episode_id: str = Field(min_length=8, max_length=128)
    objective_id: str = Field(min_length=8, max_length=128)
    submission_id: str = Field(min_length=8, max_length=128)
    correlation_id: str = Field(min_length=8, max_length=128)


class CultivationProbeRequest(BaseModel):
    """References only; probe content and exact routes are server-defined."""

    model_config = ConfigDict(extra="forbid")

    proposal_id: str = Field(min_length=8, max_length=160)
    envelope_id: str = Field(min_length=8, max_length=128)
    episode_id: str = Field(min_length=8, max_length=128)
    objective_id: str = Field(min_length=8, max_length=128)


@router.post("/cultivation/preflight")
def cultivation_preflight(
    payload: CultivationPreflightRequest,
    session: Session = Depends(get_session),
) -> dict[str, Any]:
    """Bind fixed candidate scope and source bytes, without returning text or dispatching."""
    project = session.get(orm.Project, "harness")
    book = session.scalar(select(orm.Book).where(orm.Book.project_id == "harness"))
    if project is None or book is None or project.kind != "book":
        raise HTTPException(409, detail={
            "code": "HARNESS_PROJECT_UNVERIFIED",
            "message": "The Harness book is not registered with an authoritative book identity.",
            "dispatch_started": False,
        })

    scope = candidate_scope_preflight(
        candidate_id=payload.candidate_id,
        purpose_revision=payload.purpose_revision,
        candidate_effects=["candidate_artifact"],
    )
    if not scope.get("allowed"):
        raise HTTPException(409, detail={
            "code": "CULTIVATION_SCOPE_REJECTED",
            "reason": scope.get("reason"),
            "dispatch_started": False,
        })

    roots = [str(path) for path in (book.manuscript_paths or []) if isinstance(path, str) and path]
    roots.extend(
        str(repo.path)
        for repo, _role in session.execute(
            select(orm.Repository, orm.ProjectRepository.role)
            .join(orm.ProjectRepository, orm.ProjectRepository.repository_id == orm.Repository.id)
            .where(orm.ProjectRepository.project_id == "harness")
        ).all()
        if isinstance(repo.path, str) and repo.path
    )
    source = verify_registered_candidate_source(payload.candidate_id, roots)
    if not source.get("verified"):
        raise HTTPException(409, detail={
            "code": "CULTIVATION_SOURCE_REJECTED",
            "reason": source.get("reason"),
            "dispatch_started": False,
        })

    binding = CANDIDATE_BINDINGS[payload.candidate_id]
    return {
        "schema_version": "mission.harness-cultivation-preflight.v1",
        "state": "preflight_only",
        "project_id": "harness",
        "purpose_revision": scope["purpose_revision"],
        "candidate_id": payload.candidate_id,
        "chapter_id": binding["chapter_id"],
        "finding_id": binding["finding_id"],
        "start_line": binding["start_line"],
        "end_line": binding["end_line"],
        "writer_report_id": binding["report_id"],
        "writer_report_fingerprint": binding["report_fingerprint"],
        "source": {key: source[key] for key in ("source_path", "source_sha256")},
        "objective": scope["educational_objective"],
        "educational_subobjective": scope.get("educational_subobjective"),
        "evaluation_rubric": scope["evaluation_rubric"],
        "allowed_effects": ["candidate_artifact"],
        "canonical_source_mutation": False,
        "dispatch_authorized": False,
        "dispatch_started": False,
        "blocker": "HARNESS_02B_REQUIRED",
        "message": "This preflight verifies a fixed candidate binding only. HARNESS-02B authorization is required before any Worker request.",
    }


@router.post("/cultivation/execute")
def execute_cultivation(
    payload: CultivationExecutionRequest,
    request: Request,
    session: Session = Depends(get_session),
) -> dict[str, Any]:
    """Invoke the one existing coordinator through server-owned dependencies.

    A configured runtime is installed by Mission startup. The request cannot
    supply passage text, authorization, route, reservation, or app endpoints.
    """
    runtime = getattr(request.app.state, "harness_cultivation_runtime", None)
    envelope_service = getattr(request.app.state, "envelope_service", None)
    intent_service = getattr(request.app.state, "intent_service", None)
    if not callable(runtime) or envelope_service is None or intent_service is None:
        raise HTTPException(503, detail={
            "code": "CULTIVATION_RUNTIME_UNAVAILABLE",
            "message": "Mission's governed cultivation runtime is not configured.",
            "dispatch_started": False,
        })

    project = session.get(orm.Project, "harness")
    book = session.scalar(select(orm.Book).where(orm.Book.project_id == "harness"))
    if project is None or book is None or project.kind != "book":
        raise HTTPException(409, detail={
            "code": "HARNESS_PROJECT_UNVERIFIED",
            "dispatch_started": False,
        })
    roots = [str(path) for path in (book.manuscript_paths or [])
             if isinstance(path, str) and path]
    roots.extend(str(repo.path) for repo, _role in session.execute(
        select(orm.Repository, orm.ProjectRepository.role)
        .join(orm.ProjectRepository,
              orm.ProjectRepository.repository_id == orm.Repository.id)
        .where(orm.ProjectRepository.project_id == "harness")
    ).all() if isinstance(repo.path, str) and repo.path)
    source = verify_registered_candidate_source(payload.candidate_id, roots)
    if not source.get("verified"):
        raise HTTPException(409, detail={
            "code": "CULTIVATION_SOURCE_REJECTED",
            "reason": source.get("reason"),
            "dispatch_started": False,
        })
    try:
        return runtime(
            candidate_id=payload.candidate_id,
            purpose_revision=payload.purpose_revision,
            source_bytes=(Path(source["registered_root"]) / source["source_path"]).read_bytes(),
            registered_root=source["registered_root"],
            envelope_service=envelope_service,
            intent_service=intent_service,
            envelope_id=payload.envelope_id,
            episode_id=payload.episode_id,
            objective_id=payload.objective_id,
            submission_id=payload.submission_id,
            correlation_id=payload.correlation_id,
        )
    except (OSError, ValueError, PermissionError) as exc:
        raise HTTPException(409, detail={
            "code": "CULTIVATION_PREFLIGHT_REJECTED",
            "message": str(exc),
            "dispatch_started": False,
        }) from exc


@router.post("/cultivation/probes")
def run_cultivation_probes(
    payload: CultivationProbeRequest,
    request: Request,
) -> dict[str, Any]:
    """Run only the two pre-authorized passage-free route probes."""
    runner = getattr(request.app.state, "harness_cultivation_probe_runner", None)
    envelope_service = getattr(request.app.state, "envelope_service", None)
    intent_service = getattr(request.app.state, "intent_service", None)
    if not callable(runner) or envelope_service is None or intent_service is None:
        raise HTTPException(503, detail={
            "code": "CULTIVATION_PROBE_RUNTIME_UNAVAILABLE",
            "message": "Mission's governed route-probe runtime is not configured.",
            "dispatch_started": False,
        })
    try:
        return runner(
            proposal_id=payload.proposal_id, envelope_id=payload.envelope_id,
            episode_id=payload.episode_id, objective_id=payload.objective_id,
            envelope_service=envelope_service, intent_service=intent_service)
    except (ValueError, PermissionError, OSError) as exc:
        raise HTTPException(409, detail={
            "code": "CULTIVATION_PROBE_PREFLIGHT_REJECTED",
            "message": str(exc), "dispatch_started": False,
        }) from exc


@router.get("/cultivation/status")
def cultivation_status(request: Request) -> dict[str, Any]:
    """Expose coordinator wiring and non-secret operational prerequisites."""
    runtime = getattr(request.app.state, "harness_cultivation_runtime", None)
    getter = getattr(request.app.state, "harness_worker_result_getter", None)
    receipt_getter = getattr(request.app.state, "harness_worker_terminal_receipt_getter", None)
    envelope_service = getattr(request.app.state, "envelope_service", None)
    qualification_getter = getattr(
        envelope_service, "get_harness_cultivation_route_qualification", None)
    qualification = qualification_getter() if callable(qualification_getter) else None
    operational_state_getter = getattr(
        envelope_service, "get_harness_cultivation_operational_state", None)
    operational_state = (operational_state_getter()
                         if callable(operational_state_getter) else {})
    try:
        worker_configured = bool(_worker_base(request))
    except HTTPException:
        worker_configured = False
    return {
        "schema_version": "mission.harness-cultivation-status.v1",
        "coordinator_configured": callable(runtime),
        "passage_free_probe_runtime_configured": callable(
            getattr(request.app.state, "harness_cultivation_probe_runner", None)),
        "worker_result_recovery_configured": callable(getter),
        "worker_terminal_receipts_configured": callable(receipt_getter),
        # Pairing is confirmed through the live chapter-improvement config
        # during operational preflight; this status endpoint does not itself
        # contact Workbench, so report that the gate still needs revalidation.
        "workbench_pairing": "revalidation_required",
        "writer_report": "revalidation_required",
        "route_qualification": "passed" if qualification else "not_recorded",
        "work_outcome_gates": operational_state,
        "dispatch_enabled": bool(
            callable(runtime) and qualification
            and operational_state.get("owner_approval_recorded")
            and operational_state.get("active_work_envelope_recorded")
            and operational_state.get("six_operation_reservation_plan_recorded")
            and callable(receipt_getter)),
        "worker_url_configured": worker_configured,
    }


@router.post("/cultivation/reservations")
def provision_cultivation_reservations(
        payload: HarnessReservationProvisioning, request: Request) -> dict[str, Any]:
    """Materialize the bounded plan only from an already approved owner record.

    This endpoint does not approve proposals, create Work Envelopes, dispatch
    Worker, or call a model. The Work Outcome service verifies the recorded
    human approval and exact active scope before persisting reservations.
    """
    operations = [operation.model_dump(mode="json") for operation in payload.operations]
    result = _envelope_service(request).provision_harness_cultivation_reservations(
        proposal_id=payload.proposal_id,
        envelope_id=payload.envelope_id,
        operations=operations,
        expires_at=payload.expires_at,
    )
    status = result.get("status")
    if status == "rejected":
        raise HTTPException(status_code=422, detail=result.get("error", "Reservation plan rejected"))
    if status == "conflict":
        raise HTTPException(status_code=409, detail=result.get("error", "Reservation plan conflicts with an existing plan"))
    if status not in {"provisioned", "duplicate"}:
        raise HTTPException(status_code=503, detail="Reservation provisioning did not reach a known state")
    return result


@router.get("/catalogue")
async def catalogue(request: Request) -> dict[str, Any]:
    base = _worker_base(request)
    timeout = httpx.Timeout(4.0, connect=1.0)
    async with httpx.AsyncClient(timeout=timeout, trust_env=False) as client:
        health = await _get(client, base, "/health")
        strategies_doc = await _get(client, base, "/v1/strategies")
        models_doc = await _get(client, base, "/v1/models/catalogue")
    strategies = strategies_doc.get("strategies") if isinstance(strategies_doc, dict) else None
    # Worker exposes configured routes as `approved`; this is a route list,
    # not a claim that model behavior or provider pricing has been qualified.
    models = models_doc.get("approved") if isinstance(models_doc, dict) else None
    policies = models_doc.get("policies") if isinstance(models_doc, dict) else None
    if not isinstance(strategies, list) or not isinstance(models, list) or not isinstance(policies, dict):
        raise HTTPException(502, detail="Worker catalogue contract is incomplete")
    return {
        "schema_version": "mission.harness-catalogue.v1",
        "worker": {"reachable": True, "status": health.get("status", "unknown"), "version": health.get("version", "unknown"), "base_url": base},
        "recovery": {
            "worker_retention_enabled": health.get("harness_result_retention_enabled") is True,
            "mission_retrieval_configured": callable(getattr(
                request.app.state, "harness_worker_result_getter", None)),
        },
        "strategies": [
            {**row, "availability": "available" if row.get("key") in STRATEGY_IDS else "unknown",
             "qualification": "not_asserted_by_catalogue"}
            for row in strategies if isinstance(row, dict)
        ],
        "models": models,
        "policies": policies,
        "limits": {"maximum_execution_seconds": 60, "maximum_output_tokens_per_invocation": MAX_OUTPUT_TOKENS,
                   "maximum_strategy_invocations": 2, "paid_routes": "not offered"},
        "qualification_note": "Catalogue availability does not mean a strategy is qualified for production.",
    }


@router.get("/executions")
async def executions(request: Request, episode_id: str | None = None,
                     strategy_id: str | None = None, project_key: str | None = None,
                     limit: int = 100) -> dict[str, Any]:
    if limit < 1 or limit > 100:
        raise HTTPException(422, detail="limit must be from 1 to 100")
    base = _worker_base(request)
    timeout = httpx.Timeout(5.0, connect=1.0)
    try:
        async with httpx.AsyncClient(timeout=timeout, trust_env=False) as client:
            payload = await _get(client, base, "/v1/executions")
    except HTTPException as exc:
        if exc.status_code == 404:
            # Worker is reachable but its execution ledger has no readable
            # window (ledger not configured on this Worker process). This is
            # NOT zero executions: report unavailability explicitly so the
            # UI never renders it as an empty history.
            return {"schema_version": "mission.harness-executions.v1", "executions": [],
                    "coverage": {"source": "worker_h3_execution_ledger", "read_window": 0,
                                 "truncated": False, "unavailable_is_not_zero": True,
                                 "ledger": {"available": False, "worker_http_status": 404,
                                            "reason": "Worker execution ledger has no readable window on this Worker process"}},
                    "worker": {"reachable": True, "ledger": "unavailable"}}
        raise
    rows = payload.get("executions") if isinstance(payload, dict) else None
    if not isinstance(rows, list):
        raise HTTPException(502, detail="Worker execution ledger contract is incomplete")
    rows = _correlate_rows(request, [row for row in rows if isinstance(row, dict)])
    if project_key:
        database = getattr(request.app.state, "database", None)
        if database is None:
            raise HTTPException(503, detail="Project registry is unavailable")
        with database.session() as session:
            known = {p.id for p in session.query(orm.Project).all()}
        resolved_project_id, ambiguous = _resolve_registered_project_id(project_key, list(known))
        if ambiguous:
            raise HTTPException(409, detail={
                "code": "PROJECT_IDENTITY_AMBIGUOUS",
                "message": "The project key matches multiple registered project identities; use an exact project ID.",
            })
        if resolved_project_id is None:
            raise HTTPException(404, detail=f"Unknown project '{project_key}': no such project in the Mission registry")
        wanted = _canonical_project_key(resolved_project_id)
        rows = [row for row in rows
                if row.get("mission_correlation", {}).get("status") == "verified"
                and _canonical_project_key(row.get("mission_correlation", {}).get("project_key")) == wanted]
    if episode_id:
        rows = [row for row in rows if row.get("mission_correlation", {}).get("status") == "verified"
                and row.get("mission_correlation", {}).get("episode_id") == episode_id]
    if strategy_id:
        rows = [row for row in rows if ((row.get("strategy_execution") or {}).get("strategy") or {}).get("key") == strategy_id]
    return {"schema_version": "mission.harness-executions.v1", "executions": rows[-limit:],
            "coverage": {"source": "worker_h3_execution_ledger", "read_window": len(payload.get("executions", [])),
                         "truncated": bool(payload.get("more_in_read_window")), "unavailable_is_not_zero": False,
                         "ledger": {"available": True}},
            "worker": {"reachable": True, "ledger": "readable"}}


@router.get("/executions/{request_id}")
async def execution_detail(request: Request, request_id: str) -> dict[str, Any]:
    if not re.fullmatch(r"^wrq_[a-fA-F0-9]{16,64}$", request_id):
        raise HTTPException(422, detail="Invalid Worker request id")
    base = _worker_base(request)
    timeout = httpx.Timeout(5.0, connect=1.0)
    async with httpx.AsyncClient(timeout=timeout, trust_env=False) as client:
        summary = await _get(client, base, f"/v1/executions/{request_id}")
    if not isinstance(summary, dict):
        raise HTTPException(502, detail="Worker execution detail contract is incomplete")
    return _correlate_rows(request, [summary])[0]


@router.get("/jobs")
async def jobs(request: Request) -> dict[str, Any]:
    """Observe active Worker jobs; no cancellation capability is implied."""
    base = _worker_base(request)
    timeout = httpx.Timeout(4.0, connect=1.0)
    async with httpx.AsyncClient(timeout=timeout, trust_env=False) as client:
        payload = await _get(client, base, "/v1/jobs")
    if not isinstance(payload, dict) or not isinstance(payload.get("jobs"), list):
        raise HTTPException(502, detail="Worker job observation contract is incomplete")
    safe_jobs = []
    for row in payload["jobs"][:100]:
        if not isinstance(row, dict):
            continue
        safe_jobs.append({"job_id": row.get("job_id"), "operation_id": row.get("operation_id"),
                          "stage_id": row.get("stage_id"), "status": row.get("status"),
                          "started_at": row.get("started_at"), "completed_at": row.get("completed_at"),
                          "events": [{"type": event.get("type"), "timestamp": event.get("timestamp")}
                                     for event in row.get("events", []) if isinstance(event, dict)]})
    return {"schema_version": "mission.harness-jobs.v1", "jobs": safe_jobs,
            "cancellation": "unsupported_by_this_Worker_interface"}


@router.get("/executions/{request_id}/artifacts")
async def execution_artifacts(request: Request, request_id: str) -> dict[str, Any]:
    if not re.fullmatch(r"^wrq_[a-fA-F0-9]{16,64}$", request_id):
        raise HTTPException(422, detail="Invalid Worker request id")
    base = _worker_base(request)
    timeout = httpx.Timeout(5.0, connect=1.0)
    async with httpx.AsyncClient(timeout=timeout, trust_env=False) as client:
        summary = await _get(client, base, f"/v1/executions/{request_id}")
        jobs_doc = await _get(client, base, "/v1/jobs")
    if not isinstance(summary, dict):
        raise HTTPException(502, detail="Worker execution detail contract is incomplete")
    summary = _correlate_rows(request, [summary])[0]
    job_rows = jobs_doc.get("jobs") if isinstance(jobs_doc, dict) else None
    if not isinstance(summary, dict) or not isinstance(job_rows, list):
        raise HTTPException(502, detail="Worker artifact sources have an invalid shape")
    matching = next((row for row in job_rows if isinstance(row, dict) and isinstance(row.get("result"), dict)
                     and row["result"].get("request_id") == request_id), None)
    if matching is None:
        return {"request_id": request_id, "available": False,
                "reason": "raw result is not retained by the current Worker process; H3 summary remains available",
                "summary": summary}
    result = matching["result"]
    strategy = result.get("strategy_execution") if isinstance(result.get("strategy_execution"), dict) else {}
    invocations = strategy.get("invocations") if isinstance(strategy.get("invocations"), list) else []
    safe_strategy = {key: value for key, value in strategy.items() if key != "invocations"}
    safe_strategy["invocations"] = [
        {key: value for key, value in row.items() if key in {"invocation_id", "parent_request_id", "ordinal", "purpose", "status", "requested_route", "observed_model", "started_at", "completed_at", "latency_ms", "output_digest", "output", "usage", "cost", "failure"}}
        for row in invocations if isinstance(row, dict)
    ]
    return {"request_id": request_id, "available": True, "summary": summary,
            "output": result.get("output"), "strategy_execution": safe_strategy,
            "artifact_retention": "Worker process memory; may be unavailable after Worker restart"}


@router.post("/executions")
async def launch(payload: HarnessLaunch, request: Request) -> dict[str, Any]:
    if not IDENTIFIER.fullmatch(payload.episode_id) or not IDENTIFIER.fullmatch(payload.objective_id):
        raise HTTPException(422, detail="Episode and objective must be opaque identifiers")
    if payload.strategy_id == "adaptive.v1" and payload.normalization_policy != "json-fence.v1":
        raise HTTPException(422, detail="adaptive.v1 requires json-fence.v1")
    if payload.strategy_id != "adaptive.v1" and payload.normalization_policy is not None:
        raise HTTPException(422, detail="Normalization is only supported by adaptive.v1")
    # Resolve both identities from the existing Work Outcome authority before
    # authorizing execution. Never accept caller-supplied objective text.
    episode_service = getattr(request.app.state, "episode_service", None)
    intent_service = getattr(request.app.state, "intent_service", None)
    if episode_service is None or intent_service is None:
        raise HTTPException(503, detail="Work Outcome identity services are unavailable")
    episode = episode_service.get_episode(payload.episode_id)
    objectives = intent_service.list_objectives(episode_id=payload.episode_id, limit=500)
    objective = next((row for row in objectives if row.get("id") == payload.objective_id), None)
    if (episode is None or episode.get("status") == "superseded" or objective is None
            or objective.get("status") != "current" or not isinstance(objective.get("text"), str)
            or not objective["text"].strip()):
        raise HTTPException(422, detail="Selected objective is not verified as part of the selected episode")
    episode_project_key = episode.get("project_key")
    database = getattr(request.app.state, "database", None)
    if database is not None:
        with database.session() as session:
            registered_ids = [row.id for row in session.scalars(select(orm.Project)).all()]
    else:
        registered_ids = []
    resolved_project_id, ambiguous_project = _resolve_registered_project_id(
        episode_project_key, registered_ids
    )
    if ambiguous_project:
        raise HTTPException(409, detail={
            "code": "PROJECT_IDENTITY_AMBIGUOUS",
            "message": "The episode project key matches multiple registered identities; execution is refused.",
        })
    if resolved_project_id == "harness" or episode_project_key == "harness":
        raise HTTPException(409, detail={
            "code": "HARNESS_02B_REQUIRED",
            "message": "The Harness book profile permits candidate-only work; live execution requires the separate HARNESS-02B authorization.",
        })
    if resolved_project_id is None and _canonical_project_key(episode_project_key) == "harness":
        raise HTTPException(409, detail={
            "code": "PROJECT_IDENTITY_UNVERIFIED",
            "message": "A Harness-like project basename could not be resolved to one registered project; execution is refused.",
        })
    if payload.project_key is not None and episode.get("project_key") != payload.project_key:
        raise HTTPException(422, detail="Selected episode is outside the requested project scope")

    try:
        base = _worker_base(request)
        timeout = httpx.Timeout(5.0, connect=1.0)
        async with httpx.AsyncClient(timeout=timeout, trust_env=False) as client:
            strategies_doc = await _get(client, base, "/v1/strategies")
            models_doc = await _get(client, base, "/v1/models/catalogue")
            strategies = strategies_doc.get("strategies", []) if isinstance(strategies_doc, dict) else []
            models = models_doc.get("approved", []) if isinstance(models_doc, dict) else []
            policies = models_doc.get("policies", {}) if isinstance(models_doc, dict) else {}
            strategy = next((row for row in strategies if isinstance(row, dict) and row.get("key") == payload.strategy_id), None)
            route = next((row for row in models if isinstance(row, dict) and row.get("id") == payload.model_route), None)
            policy = policies.get(payload.policy) if isinstance(policies, dict) else None
            if strategy is None:
                raise HTTPException(422, detail="Strategy is not present in the current Worker catalogue")
            if not isinstance(route, dict) or route.get("economic_tier") != "free" or route.get("data_policy") != "local_only":
                raise HTTPException(422, detail="H6 launcher permits only configured free local-only model routes")
            if not isinstance(policy, dict) or payload.model_route not in policy.get("routes", []) or policy.get("required_data_policy") != "local_only":
                raise HTTPException(422, detail="Selected policy does not authorize this local-only route")
            if not isinstance(policy.get("attempts_per_route"), int) or policy["attempts_per_route"] < 1 or policy["attempts_per_route"] > 2:
                raise HTTPException(422, detail="Selected policy exceeds the H6 two-attempt bound")
    except HTTPException as exc:
        if exc.status_code < 500:
            raise
        raise HTTPException(exc.status_code, detail={
            "code": "WORKER_PREFLIGHT_FAILED",
            "message": "Worker preflight failed before envelope registration and dispatch.",
            "dispatch_started": False,
        }) from exc

    # Existing Work Envelope is the pre-execution authorization record and
    # its digest makes retries with the same submission ID idempotent.
    try:
        envelope = _envelope_service(request).register_envelope(
            episode_id=payload.episode_id, objective_id=payload.objective_id,
            scope=f"worker-harness:{payload.submission_id}:{payload.strategy_id}:{payload.model_route}:{payload.policy}",
            acceptance_criteria=f"User-confirmed bounded Worker execution {payload.submission_id}",
            acceptance_policy_ref="h6-human-review.v1", programme_id="HARNESS-EVOLUTION-01",
            stage_id="H6", actor=payload.actor, authorization_note=payload.authorization_note,
        )
    except Exception as exc:
        raise HTTPException(503, detail={
            "code": "ENVELOPE_AUTHORIZATION_FAILED",
            "message": "Work Outcome authorization failed before Worker dispatch.",
            "dispatch_started": False,
        }) from exc
    if envelope.get("status") == "duplicate":
        raise HTTPException(409, detail={"code": "DUPLICATE_SUBMISSION", "envelope_id": envelope.get("envelope_id"),
                                           "message": "This submission ID was already authorized; no second Worker request was sent."})
    if envelope.get("status") != "completed":
        raise HTTPException(422, detail=envelope.get("error", "Work Envelope authorization failed"))

    worker_request = {
        "schema": "worker.work-request.v1", "task_id": payload.objective_id,
        "episode_id": payload.episode_id, "objective": objective["text"],
        "execution": {"backend": "model", "model": payload.model_route, "policy": payload.policy,
                      "strategy_id": payload.strategy_id,
                      **({"normalization_policy": payload.normalization_policy} if payload.normalization_policy else {})},
        "parameters": {"timeout_ms": payload.timeout_ms, "max_output_tokens": payload.max_output_tokens,
                       "data_policy": "local_only", "output_schema": {"type": "object", "additionalProperties": True}},
        "options": {"acceptance": "human"},
        "metadata": {"operation_id": envelope.get("envelope_id")},
    }
    try:
        async with httpx.AsyncClient(trust_env=False) as worker_client:
            response = await worker_client.post(
                f"{base}/v1/work", json=worker_request,
                timeout=httpx.Timeout(payload.timeout_ms / 1000 + 5, connect=1.0),
            )
    except httpx.TimeoutException as exc:
        raise HTTPException(504, detail={"code": "WORKER_OUTCOME_UNKNOWN", "envelope_id": envelope.get("envelope_id"),
                                            "message": "Worker timed out; request may have reached execution. Do not retry under a new submission ID."}) from exc
    except httpx.HTTPError as exc:
        raise HTTPException(503, detail={"code": "WORKER_UNAVAILABLE", "envelope_id": envelope.get("envelope_id"),
                                            "message": f"Worker transport failed ({type(exc).__name__}); outcome unknown."}) from exc
    if response.status_code != 200:
        raise HTTPException(502, detail={"code": "WORKER_HTTP_ERROR", "envelope_id": envelope.get("envelope_id"),
                                          "message": f"Worker returned HTTP {response.status_code}; inspect Worker evidence before retry."})
    try:
        result = response.json()
    except ValueError as exc:
        raise HTTPException(502, detail={"code": "WORKER_PROTOCOL_ERROR", "envelope_id": envelope.get("envelope_id"),
                                          "message": "Worker returned invalid JSON; outcome cannot be inferred."}) from exc
    if not isinstance(result, dict):
        raise HTTPException(502, detail={"code": "WORKER_PROTOCOL_ERROR", "envelope_id": envelope.get("envelope_id"),
                                          "message": "Worker response was not an object."})
    return {"schema_version": "mission.harness-launch.v1", "authorization": envelope,
            "correlation": {"episode_id": payload.episode_id, "objective_id": payload.objective_id,
                            "linkage": "mission-work-envelope-correlated; Worker episode fields remain caller-supplied"},
            "worker_result": result,
            "acceptance": "separate_from_execution_and_evaluation; no automatic acceptance"}
