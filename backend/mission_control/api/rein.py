"""Read-only REIN integrity API (REIN-OPS-01, owner-authorised).

GET-only. Never invokes a model, never writes, never touches the inbox.
Missing/unavailable sources return explicit unavailable envelopes, never
silent zeros. Data: rein_data/rein_snapshot.json (generated from actual
REIN operational records; refresh from REIN, never hand-edit).
"""
from __future__ import annotations

import json
from pathlib import Path

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(prefix="/api/rein", tags=["rein"])


class Available(BaseModel):
    available: bool = True
    reason: str = "ok"
    error: str | None = None


def _snapshot() -> dict:
    path = Path(__file__).resolve().parent.parent / "rein_data" / "rein_snapshot.json"
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        return {"unavailable": True, "error": str(exc)[:200]}


def _envelope(payload: dict) -> dict:
    snap = _snapshot()
    if snap.get("unavailable"):
        return {"available": False, "reason": "rein snapshot unavailable",
                "error": snap.get("error"), **{k: v for k, v in payload.items()
                                               if k in ("items", "total")}}
    return {"available": True, "reason": "ok",
            "source": snap.get("source"), "digest": snap.get("digest"),
            "observed_at": snap.get("observed_at"), **payload}


@router.get("/status")
def rein_status() -> dict:
    snap = _snapshot()
    if snap.get("unavailable"):
        return {"available": False, "reason": "rein snapshot unavailable",
                "error": snap.get("error")}
    return _envelope({"counts": snap.get("counts", {})})


@router.get("/portfolio")
def rein_portfolio() -> dict:
    snap = _snapshot()
    if snap.get("unavailable"):
        return {"available": False, "reason": "rein snapshot unavailable",
                "error": snap.get("error"), "items": [], "total": 0}
    items = snap.get("portfolio", [])
    return _envelope({"items": items, "total": len(items)})


@router.get("/investigations")
def rein_investigations() -> dict:
    snap = _snapshot()
    if snap.get("unavailable"):
        return {"available": False, "reason": "rein snapshot unavailable",
                "error": snap.get("error"), "items": [], "total": 0}
    items = [p for p in snap.get("portfolio", [])
             if p.get("verdict") not in ("inventoried",)]
    return _envelope({"items": items, "total": len(items)})


@router.get("/operations")
def rein_operations() -> dict:
    snap = _snapshot()
    if snap.get("unavailable"):
        return {"available": False, "reason": "rein snapshot unavailable",
                "error": snap.get("error"), "items": [], "total": 0}
    return _envelope({"items": snap.get("attention", []),
                      "total": len(snap.get("attention", [])),
                      "lanes": {"historical_deterministic": "active",
                                "read_only_scheduling": "active",
                                "protected_execution": "disabled",
                                "hosted_investigation": "blocked",
                                "v3_promotion": "blocked"}})
