"""Worker-backed, read-only Review Studio operations."""

from __future__ import annotations

from pathlib import Path
import ipaddress
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from mission_control.api.deps import get_session
from mission_control import editorial_ai as service
from mission_control.living_book import service as living_book_service

router = APIRouter(prefix="/api/editorial-ai", tags=["editorial-ai"])


class SourceBoundRequest(BaseModel):
    project_id: str = Field(min_length=1, max_length=160)
    chapter_id: str = Field(min_length=1, max_length=256)
    capture_ref: str = Field(min_length=1, max_length=256)
    source_mode: str = Field(min_length=1, max_length=40)
    source_sha256: str = Field(pattern=r"^[a-fA-F0-9]{64}$")
    start: int = Field(ge=0)
    end: int = Field(gt=0)
    selected_text: str = Field(min_length=1, max_length=6000)
    selected_sha256: str = Field(pattern=r"^[a-fA-F0-9]{64}$")


class GenerateRequest(SourceBoundRequest):
    idempotency_key: str = Field(min_length=8, max_length=64, pattern=r"^[A-Za-z0-9._:-]+$")
    operation: Literal["simplify", "shorten", "expand", "readability", "precision", "narrative", "alternatives", "custom"]
    instruction: str = Field(default="", max_length=1200)


class CritiqueRequest(SourceBoundRequest):
    idempotency_key: str = Field(min_length=8, max_length=64, pattern=r"^[A-Za-z0-9._:-]+$")
    candidate: str = Field(min_length=1, max_length=16000)


class ProposalRequest(SourceBoundRequest):
    idempotency_key: str = Field(min_length=8, max_length=64, pattern=r"^[A-Za-z0-9._:-]+$")
    instruction: str = Field(default="", max_length=1200)
    replacement: str = Field(min_length=1, max_length=16000)
    generation_worker_request_id: str = Field(min_length=1, max_length=128)
    generation_candidate_sha256: str = Field(pattern=r"^[a-fA-F0-9]{64}$")
    critique_worker_request_id: str = Field(min_length=1, max_length=128)
    critique_candidate_sha256: str = Field(pattern=r"^[a-fA-F0-9]{64}$")


class ProposalApprovalRequest(BaseModel):
    confirmation: Literal["APPROVE THIS EXACT PROPOSAL"]
    source_sha256: str = Field(pattern=r"^[a-fA-F0-9]{64}$")
    original_sha256: str = Field(pattern=r"^[a-fA-F0-9]{64}$")
    replacement_sha256: str = Field(pattern=r"^[a-fA-F0-9]{64}$")


def _require_stephanie_service(request: Request) -> None:
    client = request.client
    try:
        loopback = bool(client and ipaddress.ip_address(client.host).is_loopback)
    except ValueError:
        loopback = False
    if (not loopback or request.headers.get("origin") is not None
            or request.headers.get("x-mission-service-caller") != "stephanie"):
        raise HTTPException(403, detail={"code": "trusted_local_service_required",
                                         "message": "This pending-proposal endpoint accepts only the configured loopback Stephanie service caller; no human identity is implied."})


@router.get("/capabilities")
async def capabilities(request: Request, session: Session = Depends(get_session)):
    return await service.capabilities(request, session)


@router.post("/generate")
async def generate(payload: GenerateRequest, request: Request, session: Session = Depends(get_session)):
    try:
        return await service.generate(request, session, payload)
    except service.EditorialProblem as error:
        raise HTTPException(error.status, detail={"code": error.code, "message": str(error)}) from None


@router.post("/critique")
async def critique(payload: CritiqueRequest, request: Request, session: Session = Depends(get_session)):
    try:
        return await service.critique(request, session, payload)
    except service.EditorialProblem as error:
        raise HTTPException(error.status, detail={"code": error.code, "message": str(error)}) from None


@router.post("/proposals")
async def admit_proposal(payload: ProposalRequest, request: Request, session: Session = Depends(get_session)):
    try:
        return await service.admit_proposal(request, session, payload)
    except service.EditorialProblem as error:
        raise HTTPException(error.status, detail={"code": error.code, "message": str(error)}) from None


@router.post("/service/proposals")
async def admit_service_proposal(payload: ProposalRequest, request: Request, session: Session = Depends(get_session)):
    """Retain an explicitly requested pending proposal from Stephanie on loopback.

    This service identity is an operation boundary, not human authentication or
    an approval. Workbench still independently validates and persists pending.
    """
    _require_stephanie_service(request)
    try:
        return await service.admit_proposal(request, session, payload, internal_service=True)
    except service.EditorialProblem as error:
        raise HTTPException(error.status, detail={"code": error.code, "message": str(error)}) from None


async def _proposal_action(action: str, conversation_id: str, proposal_id: str,
                           request: Request, payload: dict | None = None):
    try:
        return await service.review_studio_workbench_action(
            request, conversation_id, proposal_id, action, payload,
        )
    except service.EditorialProblem as error:
        raise HTTPException(error.status, detail={"code": error.code, "message": str(error)}) from None


@router.get("/proposals/{conversation_id}/{proposal_id}")
async def proposal_state(conversation_id: str, proposal_id: str, request: Request):
    return await _proposal_action("state", conversation_id, proposal_id, request)


@router.post("/proposals/{conversation_id}/{proposal_id}/writer-validation")
async def validate_proposal(conversation_id: str, proposal_id: str, request: Request):
    return await _proposal_action("writer-validation", conversation_id, proposal_id, request)


@router.post("/proposals/{conversation_id}/{proposal_id}/approval")
async def approve_proposal(conversation_id: str, proposal_id: str, payload: ProposalApprovalRequest, request: Request):
    return await _proposal_action("approval", conversation_id, proposal_id, request, payload.model_dump())


@router.post("/proposals/{conversation_id}/{proposal_id}/apply")
async def apply_proposal(conversation_id: str, proposal_id: str, request: Request,
                         session: Session = Depends(get_session)):
    result = await _proposal_action("apply", conversation_id, proposal_id, request, {})
    result["reconciliation"] = await _refresh_after_mutation(
        conversation_id, proposal_id, request, session, action="apply",
    )
    return result


@router.post("/proposals/{conversation_id}/{proposal_id}/undo")
async def undo_proposal(conversation_id: str, proposal_id: str, request: Request,
                        session: Session = Depends(get_session)):
    result = await _proposal_action("undo", conversation_id, proposal_id, request, {})
    result["reconciliation"] = await _refresh_after_mutation(
        conversation_id, proposal_id, request, session, action="undo",
    )
    return result


async def _refresh_after_mutation(conversation_id: str, proposal_id: str,
                                  request: Request, session: Session, *, action: str) -> dict:
    """Refresh ALIVE after Workbench's verified transaction and read its live chapter back."""
    try:
        state = await service.review_studio_workbench_action(
            request, conversation_id, proposal_id, "state",
        )
        proposal = state.get("proposal") or {}
        provenance = proposal.get("provenance") or {}
        source = provenance.get("source") or {}
        review_studio = provenance.get("review_studio") or {}
        validation = review_studio.get("writer_validation") or {}
        project_id = provenance.get("project_id")
        path = proposal.get("path")
        chapter_id = Path(path).name if isinstance(path, str) and path else None
        if action == "apply":
            expected_sha256 = str(validation.get("candidate_document_fingerprint") or "").removeprefix("sha256:")
        elif action == "undo":
            expected_sha256 = str(source.get("workbench_raw_sha256") or "").removeprefix("sha256:")
        else:
            expected_sha256 = ""
        if (not isinstance(project_id, str) or not project_id or not chapter_id
                or len(expected_sha256) != 64):
            return {"status": "pending", "detail": "Workbench did not return the registered project, chapter and expected source digest."}
        refresh = await living_book_service.refresh(
            session, request.app.state.settings, project_id,
        )
        chapter = await living_book_service.chapter(
            session, request.app.state.settings, project_id, chapter_id,
        )
        refreshed_source = refresh.get("refresh") if isinstance(refresh, dict) else None
        refreshed_source = refreshed_source if isinstance(refreshed_source, dict) else {}
        observed_sha256 = chapter.get("sha256")
        matches_expected = observed_sha256 == expected_sha256
        return {
            "status": "reconciled" if matches_expected else "mismatch",
            "project_id": project_id,
            "chapter_id": chapter_id,
            "capture_ref": (refreshed_source.get("current_capture_ref")
                            or refreshed_source.get("capture_ref")
                            or refresh.get("capture_ref") or refresh.get("capture_id")),
            "expected_sha256": expected_sha256,
            "chapter_sha256": observed_sha256,
        }
    except Exception as error:
        # The Workbench transaction already succeeded. Report reconciliation as pending
        # so a caller never retries the mutation to compensate for an ALIVE outage.
        return {"status": "pending", "detail": str(error)[:300]}
