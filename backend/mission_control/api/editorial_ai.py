"""Worker-backed, read-only Review Studio operations."""

from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from mission_control.api.deps import get_session
from mission_control import editorial_ai as service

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
