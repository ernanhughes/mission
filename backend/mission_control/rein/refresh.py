"""Governed read-only REIN refresh (REIN-UI-02).

Refreshing means: run the documented REIN-10 lane A/F bounded six-repo HEAD
observation. It does not run inventory, assessment, investigations, models, or
repairs. The displayed assessment snapshot is never rewritten; a successful
refresh records a separate observation receipt, and a failed refresh never
replaces the last successful receipt or claims old evidence is current.
"""
from __future__ import annotations

import json
import subprocess
import sys
import threading
import uuid
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

from mission_control.config import RuntimeSettings

REFRESH_CONTRACT = "rein-readonly-refresh-v1"
STATUS_CONTRACT = "rein-refresh-status-v1"
SNAPSHOT_CONTRACT = "rein-mc-readonly-v1"
CAMPAIGN_REPOS = ("next", "writer", "translator", "alive", "stephanie", "bookbuilder")
ALL_SNAPSHOT_CAMPAIGN = "portfolio-accessible-batches"
MAX_REPOS = 64
EXPECTED_ACTIVATION = {
    "read_only_scheduling": "active",
    "continuous_readonly": "active",
    "protected_execution": "blocked",
    "hosted_investigation": "blocked",
    "v3_promotion": "blocked",
}
_LOCK = threading.Lock()


def snapshot_path() -> Path:
    return Path(__file__).resolve().parent.parent / "rein_data" / "rein_snapshot.json"


def _record_dir(settings: RuntimeSettings) -> Path:
    return settings.data_dir / "rein"


def latest_success_path(settings: RuntimeSettings) -> Path:
    return _record_dir(settings) / "rein_refresh.json"


def last_attempt_path(settings: RuntimeSettings) -> Path:
    return _record_dir(settings) / "rein_refresh.last_attempt.json"


def previous_path(settings: RuntimeSettings) -> Path:
    return _record_dir(settings) / "rein_refresh.previous.json"


def _read_json(path: Path) -> dict[str, Any] | None:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except Exception:
        return None


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(payload, indent=1), encoding="utf-8")
    temp.replace(path)


def _read_snapshot() -> tuple[dict[str, Any] | None, str | None]:
    try:
        data = json.loads(snapshot_path().read_text(encoding="utf-8"))
    except Exception as exc:
        return None, f"REIN snapshot unavailable: {str(exc)[:200]}"
    if not isinstance(data, dict) or data.get("contract") != SNAPSHOT_CONTRACT:
        return None, "REIN snapshot contract is unsupported"
    return data, None


def _campaign_repos(snapshot: dict[str, Any] | None) -> tuple[str, ...]:
    """All snapshot repositories, bounded to the runner's hard limit.

    The runner performs the actual accessible/git filtering and records every
    unavailable/unsupported repository explicitly. No assessment is implied.
    """
    names: list[str] = []
    if isinstance(snapshot, dict):
        for item in snapshot.get("portfolio", []) if isinstance(snapshot.get("portfolio"), list) else []:
            if isinstance(item, dict) and item.get("repo"):
                name = str(item["repo"])
                if name not in names:
                    names.append(name)
    return tuple(names[:MAX_REPOS])


def _age_label(observed_at: str | None) -> str:
    if not observed_at:
        return "Age unknown"
    try:
        observed = date.fromisoformat(observed_at[:10])
    except ValueError:
        return "Age unknown"
    days = (datetime.now(timezone.utc).date() - observed).days
    if days < 0:
        return "Dated in the future"
    if days == 0:
        return "Same day"
    if days == 1:
        return "1 day old"
    return f"{days} days old"


def _assessment_block(snapshot: dict[str, Any] | None) -> dict[str, Any]:
    if not snapshot:
        return {
            "available": False,
            "status": "unavailable",
            "note": "The displayed assessment snapshot is unavailable.",
        }
    counts = snapshot.get("counts") if isinstance(snapshot.get("counts"), dict) else {}
    return {
        "available": True,
        "status": "historical",
        "contract": snapshot.get("contract"),
        "digest": snapshot.get("digest"),
        "observed_at": snapshot.get("observed_at"),
        "age": _age_label(snapshot.get("observed_at")),
        "source": snapshot.get("source"),
        "coverage": {
            "repos_inventoried": counts.get("repos_inventoried"),
            "repos_profiled": counts.get("repos_profiled"),
            "attention_records": len(snapshot.get("attention", []))
            if isinstance(snapshot.get("attention"), list)
            else 0,
            "portfolio_records": len(snapshot.get("portfolio", []))
            if isinstance(snapshot.get("portfolio"), list)
            else 0,
            "workflow_records": len(snapshot.get("workflows", []))
            if isinstance(snapshot.get("workflows"), list)
            else 0,
        },
        "refreshed_by_this_operation": False,
        "note": "Refresh performs read-only HEAD observation only; it does not re-run assessment.",
    }


def load_status(settings: RuntimeSettings) -> dict[str, Any]:
    snapshot, snapshot_error = _read_snapshot()
    latest = _read_json(latest_success_path(settings))
    attempt = _read_json(last_attempt_path(settings))
    previous = _read_json(previous_path(settings))
    script = (settings.rein_checkout_dir / "scripts" / "readonly_refresh.py").resolve()
    script_available = script.is_file()
    store = settings.rein_refresh_store.resolve()
    store_valid = store.is_relative_to(settings.rein_checkout_dir.resolve())
    attempt_failed = bool(attempt and attempt.get("status") != "completed")
    status_text = (
        f"Last refresh attempt failed: {attempt.get('last_error') or 'unknown error'}. "
        "The last successful observation is kept, and the assessment snapshot is unchanged."
        if attempt_failed
        else (
            "No read-only refresh has been recorded. The displayed assessment remains historical."
            if latest is None
            else "Read-only observation recorded. The displayed assessment itself was not re-run."
        )
    )
    return {
        "available": True,
        "reason": "ok",
        "contract": STATUS_CONTRACT,
        "assessment": _assessment_block(snapshot),
        "latest_success": latest,
        "last_attempt": attempt,
        "previous": previous,
        "age": _age_label(latest.get("observed_at") if latest else None),
        "displayed_assessment_age": _age_label(
            snapshot.get("observed_at") if snapshot else None
        ),
        "status_text": status_text,
        "last_attempt_failed": attempt_failed,
        "old_evidence_presented_as_current": False,
        "can_refresh": bool(script_available and store_valid and snapshot is not None),
        "cannot_refresh_reason": (
            None
            if script_available and store_valid and snapshot is not None
            else (
                snapshot_error
                or ("refresh runner missing" if not script_available else "refresh store is outside the REIN checkout")
            )
        ),
        "restrictions": {
            "read_only_head_observation": True,
            "inventory_refreshed": False,
            "assessment_refreshed": False,
            "investigations_executed": False,
            "models_invoked": False,
            "repairs_executed": False,
            "repository_writes": False,
            "coverage": {
                "campaign": (
                    (latest or {}).get("coverage", {}).get("campaign")
                    if isinstance((latest or {}).get("coverage"), dict)
                    else ALL_SNAPSHOT_CAMPAIGN
                ),
                "repos": [item.get("repo") for item in (latest or {}).get("repos", []) if isinstance(item, dict)],
                "snapshot_repositories": list(_campaign_repos(snapshot)),
                "assessment_snapshot_unchanged": True,
            },
        },
        "source": {
            "refresh_runner": str(script),
            "refresh_store": str(store),
            "assessment_snapshot": str(snapshot_path()),
        },
    }


def _invoke_script(settings: RuntimeSettings) -> dict[str, Any]:
    script = (settings.rein_checkout_dir / "scripts" / "readonly_refresh.py").resolve()
    checkout = settings.rein_checkout_dir.resolve()
    if not script.is_file() or not script.is_relative_to(checkout):
        raise RuntimeError("read-only refresh runner is missing")
    workspace = settings.rein_workspace_dir.resolve()
    if not workspace.is_dir():
        raise RuntimeError("REIN workspace is unavailable")
    store = settings.rein_refresh_store.resolve()
    if not store.is_relative_to(checkout):
        raise RuntimeError("refresh store must be inside the REIN checkout")
    snapshot = snapshot_path().resolve()
    snapshot_data, snapshot_error = _read_snapshot()
    if snapshot_data is None:
        raise RuntimeError(snapshot_error or "REIN snapshot unavailable")
    repos = _campaign_repos(snapshot_data)
    if not repos:
        raise RuntimeError("REIN snapshot contains no repositories to observe")
    command = [
        sys.executable,
        str(script),
        "--workspace",
        str(workspace),
        "--repos",
        ",".join(repos),
        "--snapshot",
        str(snapshot),
        "--store",
        str(store),
        "--batch-size",
        "12",
    ]
    completed = subprocess.run(
        command,
        cwd=str(checkout),
        capture_output=True,
        text=True,
        timeout=120,
    )
    stdout = (completed.stdout or "").strip()
    stderr = (completed.stderr or "").strip()
    if not stdout:
        raise RuntimeError(
            f"refresh runner returned no receipt (exit {completed.returncode}): {stderr[-400:]}"
        )
    try:
        payload = json.loads(stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"refresh runner receipt is not JSON: {exc}") from exc
    if not isinstance(payload, dict):
        raise RuntimeError("refresh runner receipt is not an object")
    if completed.returncode not in (0, 3):
        raise RuntimeError(
            f"refresh runner exited {completed.returncode}: {stderr[-400:] or 'no stderr'}"
        )
    return payload


def _validate_payload(payload: dict[str, Any]) -> str | None:
    if payload.get("contract") != REFRESH_CONTRACT:
        return "refresh runner contract mismatch"
    activation = payload.get("activation") if isinstance(payload.get("activation"), dict) else {}
    for lane, expected in EXPECTED_ACTIVATION.items():
        if activation.get(lane) != expected:
            return f"activation restriction failed for {lane}: {activation.get(lane)!r}"
    coverage = payload.get("coverage") if isinstance(payload.get("coverage"), dict) else {}
    if coverage.get("models_invoked") or coverage.get("investigations_executed"):
        return "refresh runner reported a forbidden model or investigation"
    if coverage.get("repairs_executed") or coverage.get("inventory_refreshed"):
        return "refresh runner reported a forbidden inventory or repair operation"
    if coverage.get("assessment_performed"):
        return "refresh runner reported a forbidden assessment"
    if int(coverage.get("succeeded") or 0) < 1:
        return "refresh runner observed no repositories"
    if payload.get("status") != "completed":
        return "refresh runner did not complete"
    return None


def _enrich(payload: dict[str, Any], snapshot: dict[str, Any] | None) -> dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat()
    enriched = dict(payload)
    enriched["refresh_id"] = f"rein-refresh-{uuid.uuid4().hex[:12]}"
    enriched["recorded_at"] = now
    enriched["assessment"] = _assessment_block(snapshot)
    enriched["snapshot_file_untouched"] = True
    return enriched


def run_refresh(settings: RuntimeSettings) -> dict[str, Any]:
    if not _LOCK.acquire(blocking=False):
        return {
            "available": False,
            "reason": "refresh already running",
            "contract": STATUS_CONTRACT,
            "status": "busy",
        }
    try:
        snapshot, snapshot_error = _read_snapshot()
        repos = _campaign_repos(snapshot)
        if snapshot is None:
            failure = {
                "contract": STATUS_CONTRACT,
                "status": "failed",
                "observed_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
                "recorded_at": datetime.now(timezone.utc).isoformat(),
                "last_error": snapshot_error or "REIN snapshot unavailable",
                "coverage": {
                    "campaign": ALL_SNAPSHOT_CAMPAIGN,
                    "requested": len(repos),
                    "succeeded": 0,
                    "failed": len(repos),
                    "assessment_performed": False,
                },
            }
            _write_json(last_attempt_path(settings), failure)
            return {"available": True, "reason": "ok", "attempt": failure, **load_status(settings)}
        try:
            payload = _invoke_script(settings)
            error = _validate_payload(payload)
        except Exception as exc:
            payload = None
            error = str(exc)[:500]
        if payload is None or error:
            failure = {
                "contract": STATUS_CONTRACT,
                "status": "failed",
                "observed_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
                "recorded_at": datetime.now(timezone.utc).isoformat(),
                "last_error": error or "refresh failed",
                "assessment": _assessment_block(snapshot),
                "previous_success_unchanged": True,
                "coverage": {
                    "campaign": ALL_SNAPSHOT_CAMPAIGN,
                    "requested": len(repos),
                    "succeeded": 0,
                    "failed": len(repos),
                    "assessment_performed": False,
                },
                "preserved_snapshot": {
                    "digest": snapshot.get("digest"),
                    "observed_at": snapshot.get("observed_at"),
                },
            }
            _write_json(last_attempt_path(settings), failure)
            return {"available": True, "reason": "ok", "attempt": failure, **load_status(settings)}
        enriched = _enrich(payload, snapshot)
        latest = _read_json(latest_success_path(settings))
        if latest is not None:
            _write_json(previous_path(settings), latest)
        _write_json(latest_success_path(settings), enriched)
        _write_json(last_attempt_path(settings), enriched)
        return {"available": True, "reason": "ok", "attempt": enriched, **load_status(settings)}
    finally:
        _LOCK.release()
