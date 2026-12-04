"""Dispatch eligibility for REIN action proposals (REIN-UI-02).

No REIN action dispatch route is activated. The only qualified handoff is the
operator copying a prompt outside Mission Control; that is not a dispatch and
is not executed by this application. The inspected candidate routes remain
blocked for the exact reasons returned below.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

DISPATCH_CONTRACT = "rein-dispatch-preview-v1"


def dispatch_status() -> dict[str, Any]:
    inspected = [
        {
            "route": "Mission /api/work-envelopes",
            "qualified": False,
            "missing": (
                "Requires an existing Work episode_id/objective and pre-authorised intent. "
                "A REIN action proposal has no episode/objective binding; registering one "
                "would invent that binding."
            ),
        },
        {
            "route": "Worker POST /v1/work",
            "qualified": False,
            "missing": (
                "Worker accepts a prompt but has no REIN action/approval contract, no binding "
                "to this pending proposal, and no repository-scoped acceptance record. Mission "
                "has no approved Worker dispatch adapter for REIN actions."
            ),
        },
        {
            "route": "OpenCode session execution",
            "qualified": False,
            "missing": (
                "No Mission-owned OpenCode launch contract for REIN actions; browser or shell "
                "execution is prohibited by the commission."
            ),
        },
        {
            "route": "Manual clipboard handoff",
            "qualified": True,
            "is_dispatch": False,
            "missing": None,
            "note": (
                "The operator may copy the prompt and work outside Mission Control. This is a "
                "handoff, not Mission dispatch, approval, or execution."
            ),
        },
    ]
    return {
        "available": True,
        "reason": "ok",
        "contract": DISPATCH_CONTRACT,
        "status": "blocked",
        "route": None,
        "dispatch_available": False,
        "qualified_dispatch_routes": 0,
        "approval_required": True,
        "checks_at": datetime.now(timezone.utc).isoformat(),
        "reason_text": (
            "BLOCKED — no governed REIN action dispatch contract exists. Pending retention is "
            "not approval; no execution route is activated."
        ),
        "inspected_routes": inspected,
        "preview": {
            "target": None,
            "route": None,
            "prompt_source": "saved REIN action proposal",
            "resource_estimate": "Unknown; no dispatch route is qualified.",
            "approval": "Not requested. Pending status cannot be treated as approval.",
            "freshness": "Preview must state the source snapshot digest and observation age.",
            "restrictions": [
                "No model calls.",
                "No repository writes, commands, repairs, deployments, or purchases.",
                "No browser/shell execution.",
                "No approval inference from a saved pending action.",
            ],
        },
        "safe_handoff": {
            "available": True,
            "route": "manual clipboard",
            "is_dispatch": False,
            "note": "Copying a prompt is allowed but executes nothing in Mission Control.",
        },
    }
