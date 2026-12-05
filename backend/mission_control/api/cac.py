"""CAC Application Catalogue and Explorer (read-only).

This module projects the Cultivation Application Contract (CAC) into Mission
Control without creating a second catalogue of record. It reconciles with the
existing repository inventory (``cultivation_repo_states``) and application
registry (``applications``), and adds a read-only projection over manifests.

It never executes project code, never imports an application, and never treats
manifest content as instructions. Only ``cultivation-app.json`` files under the
configured roots are read, size-bounded and path-contained.

Four logical representations are kept distinct:

* declaration  — what the application says it is and claims it can do;
* observation  — time-dependent health/source facts, with staleness;
* qualification— evidence-grounded determinations (never self-upgraded);
* understanding— interpretations derived from the above, marked as such.
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from mission_control.api.deps import get_session
from mission_control.core.paths import is_within

router = APIRouter(prefix="/api/cac", tags=["cac"])

MANIFEST_NAME = "cultivation-app.json"
MAX_MANIFEST_BYTES = 1_000_000
DEFAULT_ROOTS = (r"C:\Projects",)
EXCLUDED_DIRS = {
    "node_modules", ".venv", "venv", "__pycache__", ".git", ".pytest_cache",
    ".ruff_cache", "dist", "build", "target", ".next", ".turbo", "worktrees",
    ".inspect", "output", "qual", "qual-scratch", "evidence-local",
}

STATUS_VOCABULARY = ("healthy", "degraded", "unavailable", "blocked", "unknown", "unsupported")
PARTICIPATION_LEVELS = (0, 1, 2, 3, 4, 5)


# --------------------------------------------------------------------- helpers


def _manifest_roots() -> list[Path]:
    configured = os.environ.get("CAC_MANIFEST_ROOTS", "").strip()
    if configured:
        return [Path(part).expanduser() for part in configured.split(os.pathsep) if part.strip()]
    roots: list[Path] = []
    for candidate in DEFAULT_ROOTS:
        path = Path(candidate)
        if path.is_dir():
            roots.append(path)
    return roots


def _max_depth() -> int:
    try:
        return max(1, int(os.environ.get("CAC_MANIFEST_MAX_DEPTH", "2")))
    except ValueError:
        return 2


def _read_manifest(path: Path) -> tuple[dict | None, str | None]:
    try:
        size = path.stat().st_size
        if size > MAX_MANIFEST_BYTES:
            return None, f"manifest exceeds {MAX_MANIFEST_BYTES} bytes"
        with path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
        if not isinstance(data, dict):
            return None, "manifest is not a JSON object"
        return data, None
    except (OSError, ValueError) as exc:
        return None, f"unreadable manifest: {type(exc).__name__}: {exc}"[:300]


def _scan_manifests() -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []
    seen: set[str] = set()
    for root in _manifest_roots():
        if not root.is_dir():
            continue
        base = root.resolve(strict=False)
        for dirpath, dirnames, filenames in os.walk(root):
            rel = Path(dirpath).relative_to(root) if dirpath != str(root) else Path(".")
            depth = 0 if str(rel) == "." else len(rel.parts)
            dirnames[:] = [name for name in dirnames if name not in EXCLUDED_DIRS]
            if depth >= _max_depth():
                dirnames[:] = []
            if MANIFEST_NAME not in filenames:
                continue
            candidate = (Path(dirpath) / MANIFEST_NAME).resolve(strict=False)
            if not is_within(candidate, base):
                continue
            key = os.path.normcase(str(candidate))
            if key in seen:
                continue
            seen.add(key)
            manifest, error = _read_manifest(candidate)
            found.append({
                "path": str(candidate),
                "repo_path": str(candidate.parent),
                "manifest": manifest,
                "error": error,
                "observed_at": candidate.stat().st_mtime if candidate.is_file() else None,
            })
    found.sort(key=lambda item: str(item.get("path", "")).lower())
    return found


def _parse_ts(value: Any) -> datetime | None:
    if not value or not isinstance(value, str):
        return None
    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return None  # naive timestamps are not comparable
    return parsed


def _stale(expires_at: Any, now: datetime) -> bool:
    if not expires_at:
        return False
    parsed = _parse_ts(expires_at)
    if parsed is None:
        # Malformed or naive timestamps are never evidence of freshness.
        return True
    return parsed < now


def _effective_status(dimension: dict[str, Any], now: datetime) -> tuple[str, bool]:
    status = str(dimension.get("status") or "unknown")
    if status not in STATUS_VOCABULARY:
        status = "unknown"
    stale = _stale(dimension.get("expires_at"), now)
    if stale and status not in ("unknown", "unsupported"):
        return "unknown", True
    return status, stale


def _application_block(manifest: dict[str, Any]) -> dict[str, Any]:
    app = manifest.get("application")
    return app if isinstance(app, dict) else {}


def _capabilities(manifest: dict[str, Any]) -> list[dict[str, Any]]:
    caps = manifest.get("capabilities")
    return [c for c in caps if isinstance(c, dict)] if isinstance(caps, list) else []


def _app_id(manifest: dict[str, Any]) -> str:
    return str(_application_block(manifest).get("id") or "")


def _split_qualified(qid: str) -> tuple[str, str]:
    app_id, _, cap_id = qid.partition(":")
    return app_id, cap_id


def _inventory(session: Session) -> dict[str, Any]:
    """Reconcile with existing inventory tables; never invent counts."""
    inventory: dict[str, Any] = {"available": False, "inventoried": 0, "applications_registered": 0}
    try:
        from mission_control.models import Application as _Application
        from mission_control.models import CultivationRepoState as _RepoState

        inventory["inventoried"] = int(session.scalar(select(func.count()).select_from(_RepoState)) or 0)
        inventory["applications_registered"] = int(
            session.scalar(select(func.count()).select_from(_Application)) or 0)
        inventory["available"] = True
    except Exception:  # noqa: BLE001 - catalogue must remain readable
        pass
    return inventory


def _repo_state_for(path: str, session: Session) -> dict[str, Any] | None:
    """Best-effort match of a manifest directory to an inventoried repo state."""
    if not path:
        return None
    try:
        from mission_control.models import CultivationRepoState as _RepoState

        needle = os.path.normcase(os.path.abspath(path))
        name = Path(path).name
        rows = session.scalars(select(_RepoState)).all()
        for row in rows:
            value = os.path.normcase(str(getattr(row, "repo_uid", "") or ""))
            if value and (value.endswith(needle) or needle.endswith(value)):
                return {"repo_id": row.repo_id, "qualification": row.qualification,
                        "classification": row.classification, "lifecycle": row.lifecycle_stage,
                        "evidence": row.evidence, "decided_at": row.decided_at}
    except Exception:  # noqa: BLE001
        return None
    return None


def _declaration(manifest: dict[str, Any], path: str) -> dict[str, Any]:
    app = _application_block(manifest)
    ts_now = time.time()
    return {
        "representation": "declaration",
        "provenance": {"source": "cultivation-app.json", "path": path, "read_at": ts_now},
        "application": {
            "id": _app_id(manifest),
            "name": app.get("name"),
            "version": app.get("version"),
            "kind": app.get("kind"),
            "category": app.get("category"),
            "purpose": app.get("purpose"),
            "purpose_authority": app.get("purpose_authority"),
            "owner": app.get("owner"),
            "repository": app.get("repository"),
            "homepage": app.get("homepage"),
            "participation_level": app.get("participation_level"),
            "participation_basis": app.get("participation_basis"),
        },
        "capabilities": [
            {
                "id": cap.get("id"),
                "qualified_id": f"{_app_id(manifest)}:{cap.get('id')}",
                "name": cap.get("name"),
                "description": cap.get("description"),
                "side_effects": cap.get("side_effects"),
                "read_only": cap.get("read_only"),
                "requires_approval": cap.get("requires_approval"),
                "risk": cap.get("risk"),
                "maturity": cap.get("maturity"),
                "operational_status": cap.get("operational_status"),
                "accessibility": cap.get("accessibility") or [],
                "evidence": cap.get("evidence") or [],
                "limitations": cap.get("limitations") or {},
            }
            for cap in _capabilities(manifest)
        ],
        "operations": manifest.get("operations") if isinstance(manifest.get("operations"), dict) else {},
        "interfaces": manifest.get("interfaces") if isinstance(manifest.get("interfaces"), dict) else {},
        "permissions": manifest.get("permissions") if isinstance(manifest.get("permissions"), dict) else {},
        "events": manifest.get("events") if isinstance(manifest.get("events"), dict) else {},
    }


def _observation(manifest: dict[str, Any], now: datetime) -> dict[str, Any]:
    health = manifest.get("health") if isinstance(manifest.get("health"), dict) else {}
    dims_raw = health.get("dimensions") if isinstance(health.get("dimensions"), dict) else {}
    dimensions: dict[str, Any] = {}
    any_stale = False
    for name in ("infrastructure", "functional", "operational", "quality", "purpose"):
        dim = dims_raw.get(name) if isinstance(dims_raw.get(name), dict) else {}
        status, stale = _effective_status(dim, now)
        any_stale = any_stale or stale
        dimensions[name] = {
            "status": status,
            "declared_status": dim.get("status") or "unknown",
            "stale": stale,
            "summary": dim.get("summary") or "",
            "source": dim.get("source") or "declared",
            "observed_at": dim.get("observed_at"),
            "revision": dim.get("revision"),
            "expires_at": dim.get("expires_at"),
            "qualification": dim.get("qualification") or "declared",
            "evidence": dim.get("evidence") or [],
        }
    source = manifest.get("source") if isinstance(manifest.get("source"), dict) else {}
    return {
        "representation": "observation",
        "provenance": {"source": "cultivation-app.json health/source block"},
        "dimensions": dimensions,
        "readiness": _derive_readiness(dimensions),
        "any_stale": any_stale,
        "source": {
            "repository": source.get("repository"),
            "revision": source.get("revision"),
            "branch": source.get("branch"),
            "dirty": bool(source.get("dirty")),
            "dirty_files": source.get("dirty_files") or [],
            "observed_at": source.get("observed_at"),
            "observed_by": source.get("observed_by"),
        },
        "activity": manifest.get("activity") if isinstance(manifest.get("activity"), dict) else {},
        "problems": health.get("problems") if isinstance(health.get("problems"), list) else [],
        "dependencies": health.get("dependencies") if isinstance(health.get("dependencies"), list) else [],
    }


def _derive_readiness(dimensions: dict[str, Any]) -> str:
    statuses = [dimensions[name]["status"] for name in ("infrastructure", "functional", "operational")]
    for negative in ("blocked", "unavailable", "degraded"):
        if negative in statuses:
            return negative
    if statuses and all(status == "healthy" for status in statuses):
        return "healthy"
    return "unknown"


def _qualification(manifest: dict[str, Any], repo_state: dict[str, Any] | None,
                   manifest_error: str | None) -> dict[str, Any]:
    conformance = manifest.get("conformance") if isinstance(manifest.get("conformance"), dict) else {}
    basis = str(conformance.get("qualification_basis") or "declared")
    claimed = conformance.get("level_claim")
    # Independent qualification requires an external record. A self-reported
    # conformance block never becomes independent qualification.
    independent = None
    independent_reason = "No independent qualification record is stored; self-reported conformance is not independent qualification. Inventory repo-state qualification is informational only and does not confer an independent level."
    # An inventory repo-state marked qualified/verified is not an independent
    # qualification record and carries no independent participation level.
    return {
        "representation": "qualification",
        "provenance": {"source": "cultivation-app.json conformance + inventory repo-state"},
        "claimed_level": claimed,
        "claimed_basis": basis,
        "schema_valid": conformance.get("schema_valid"),
        "negative_tests": conformance.get("negative_tests") or [],
        "independent_level": independent,
        "independent_basis": independent_reason,
        "repo_state": repo_state,
        "manifest_valid": manifest_error is None,
        "manifest_error": manifest_error,
    }


def _understanding(manifest: dict[str, Any]) -> dict[str, Any]:
    improvement = manifest.get("improvement") if isinstance(manifest.get("improvement"), dict) else {}
    needs = manifest.get("needs") if isinstance(manifest.get("needs"), dict) else {}
    return {
        "representation": "understanding",
        "provenance": {"source": "derived from declared improvement/needs blocks; interpretation only"},
        "limitations": improvement.get("limitations") or [],
        "opportunities": improvement.get("opportunities") or [],
        "known_issues": improvement.get("known_issues") or [],
        "blockers": needs.get("blockers") or [],
        "missing_resources": needs.get("missing_resources") or [],
        "uncertainty": "Understanding is interpretation, not fact. It never grants authority.",
    }


def _source_observation(repo_path: str) -> dict[str, Any] | None:
    try:
        import sys as _sys
        cultivation_src = r"C:\Projects\cultivation\src"
        if cultivation_src not in _sys.path:
            _sys.path.insert(0, cultivation_src)
        from cultivation import observe_source as _observe

        return _observe(repo_path)
    except Exception:  # noqa: BLE001 - source observation must never break catalogue
        return None


def _annotate_source_observation(obs: dict[str, Any] | None, manifest: dict[str, Any]) -> dict[str, Any] | None:
    if not isinstance(obs, dict):
        return obs
    manifest_block = manifest.get("source") if isinstance(manifest.get("source"), dict) else None
    manifest_revision = manifest_block.get("revision") if isinstance(manifest_block, dict) else None
    result = dict(obs)
    if manifest_revision is not None and obs.get("revision") is not None:
        result["manifest_revision"] = manifest_revision
        result["revision_matches_manifest"] = obs.get("revision") == manifest_revision
        if not result["revision_matches_manifest"]:
            result["stale_manifest_evidence"] = True
    return result


def _entry(record: dict[str, Any], session: Session, now: datetime) -> dict[str, Any]:
    manifest = record.get("manifest") or {}
    error = record.get("error")
    repo_state = _repo_state_for(record.get("repo_path", ""), session)
    declaration = _declaration(manifest, record.get("path", "")) if manifest else None
    observation = _observation(manifest, now) if manifest else None
    qualification = _qualification(manifest, repo_state, error) if manifest else None
    understanding = _understanding(manifest) if manifest else None
    app = declaration["application"] if declaration else {}
    return {
        "app_id": app.get("id"),
        "name": app.get("name"),
        "kind": app.get("kind"),
        "category": app.get("category"),
        "purpose": app.get("purpose"),
        "manifest_path": record.get("path"),
        "repo_path": record.get("repo_path"),
        "declaration": declaration,
        "observation": observation,
        "qualification": qualification,
        "understanding": understanding,
        "source_observation": _annotate_source_observation(_source_observation(record.get("repo_path", "")), manifest),
        "error": error,
    }


def _summary_item(entry: dict[str, Any]) -> dict[str, Any]:
    decl = entry["declaration"]["application"] if entry.get("declaration") else {}
    obs = entry.get("observation") or {}
    qual = entry.get("qualification") or {}
    dims = obs.get("dimensions") or {}
    return {
        "app_id": entry.get("app_id"),
        "name": entry.get("name"),
        "kind": entry.get("kind"),
        "category": entry.get("category"),
        "purpose": entry.get("purpose"),
        "manifest_path": entry.get("manifest_path"),
        "repo_path": entry.get("repo_path"),
        "declared_participation": decl.get("participation_level"),
        "participation_basis": decl.get("participation_basis"),
        "independent_qualification": qual.get("independent_level"),
        "qualification_basis": qual.get("claimed_basis"),
        "readiness": obs.get("readiness") or "unknown",
        "any_stale": bool(obs.get("any_stale")),
        "dimensions": {name: dims[name]["status"] for name in dims},
        "capability_count": len(entry["declaration"]["capabilities"]) if entry.get("declaration") else 0,
        "has_error": bool(entry.get("error")),
        "error": entry.get("error"),
    }


# ------------------------------------------------------- observation surfaces

# Explicit, approved read-only health surfaces. Only loopback hosts are allowed
# so a manifest can never direct the catalogue at an arbitrary remote target.
OBSERVATION_TARGETS: dict[str, str] = {
    "worker": "http://127.0.0.1:7317/health",
    "mission": "http://127.0.0.1:8790/api/health",
    "alive": "http://127.0.0.1:8000/api/v1/health",
    "workbench": "http://127.0.0.1:7420/",
    "reader": "http://127.0.0.1:8001/health",
}


def _is_loopback(url: str) -> bool:
    try:
        parsed = urllib.parse.urlparse(url)
    except ValueError:
        return False
    return parsed.scheme in ("http", "https") and (parsed.hostname or "").lower() in (
        "127.0.0.1", "localhost", "::1")


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _probe_health(url: str, *, timeout: float = 3.0) -> dict[str, Any]:
    """Read one loopback health surface. Never mutates, never infers."""
    if not _is_loopback(url):
        return {"status": "unknown", "reason": "non-loopback surface rejected",
                "observed_at": None, "http_status": None, "latency_ms": None, "payload": None}
    started = time.time()
    try:
        request = urllib.request.Request(url, method="GET", headers={"Accept": "application/json"})
        # Disable automatic redirect following and ignore any configured proxies so
        # a loopback observation cannot be redirected or tunnelled elsewhere.
        opener = urllib.request.build_opener(_NoRedirectHandler, urllib.request.ProxyHandler({}))
        with opener.open(request, timeout=timeout) as response:
            body = response.read(64 * 1024)
            latency = round((time.time() - started) * 1000, 1)
            payload = None
            if body:
                try:
                    payload = json.loads(body.decode("utf-8", errors="replace"))
                except ValueError:
                    payload = None
            return {
                "status": "healthy" if 200 <= response.status < 300 else "degraded",
                "http_status": response.status,
                "latency_ms": latency,
                "observed_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
                "payload": payload,
                "reason": None,
            }
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
        return {
            "status": "unknown",
            "http_status": None,
            "latency_ms": round((time.time() - started) * 1000, 1),
            "observed_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "payload": None,
            "reason": f"observation unavailable: {type(exc).__name__}",
        }


# --------------------------------------------------------------------- endpoints


@router.get("/summary")
def cac_summary(session: Session = Depends(get_session)) -> dict:
    """Inventory vs CAC participation. No project code is executed."""
    now = datetime.now(timezone.utc)
    records = _scan_manifests()
    entries = [_entry(record, session, now) for record in records]
    inventory = _inventory(session)
    inventors = inventory["inventoried"]
    pilots = len(entries)
    coverage = round(100.0 * pilots / inventors, 1) if inventors else None
    return {
        "available": True,
        "inventoried": inventors,
        "cac_participants": pilots,
        "coverage_pct": coverage,
        "applications_registered": inventory["applications_registered"],
        "manifest_roots": [str(path) for path in _manifest_roots()],
        "note": (
            "Inventoried comes from the existing cultivation_repo_states inventory; CAC participation "
            "counts readable cultivation-app.json manifests. Coverage is participants/inventoried, not "
            "a quality measure."
        ),
    }


@router.get("/observations")
def cac_observations(session: Session = Depends(get_session)) -> dict:
    """On-demand read-only observations vs declarations.

    Only explicitly registered loopback surfaces are probed. Unavailable
    surfaces stay ``unknown``; a declaration is never presented as an
    observation.
    """
    now = datetime.now(timezone.utc)
    records = _scan_manifests()
    declared: dict[str, dict[str, Any]] = {}
    for record in records:
        entry = _entry(record, session, now)
        app_id = entry.get("app_id")
        if not app_id:
            continue
        obs = entry.get("observation") or {}
        declared[app_id] = {
            "readiness": obs.get("readiness", "unknown"),
            "any_stale": bool(obs.get("any_stale")),
            "source": "declaration",
            "manifest_path": entry.get("manifest_path"),
        }
    observed: dict[str, dict[str, Any]] = {}
    for app_id, url in OBSERVATION_TARGETS.items():
        result = _probe_health(url)
        observed[app_id] = {
            **result,
            "surface": url,
            "source": "on-demand read-only probe",
            "declared_in_catalogue": app_id in declared,
        }
    return {
        "available": True,
        "observed_at": now.isoformat().replace("+00:00", "Z"),
        "observed": observed,
        "declared": declared,
        "note": (
            "Observed values come only from explicitly registered loopback health surfaces. "
            "An unavailable surface stays unknown; a declaration is never an observation. "
            "No inference, workload, repair or state change is performed."
        ),
    }


@router.get("/catalogue")
def cac_catalogue(
    q: str = Query(default=""),
    category: str = Query(default=""),
    participation: int | None = Query(default=None, ge=0, le=5),
    stale: bool | None = Query(default=None),
    has_error: bool | None = Query(default=None),
    session: Session = Depends(get_session),
) -> dict:
    """Read-only application catalogue. Manifests are data, never instructions."""
    now = datetime.now(timezone.utc)
    entries = [_entry(record, session, now) for record in _scan_manifests()]
    items = [_summary_item(entry) for entry in entries]
    if q:
        needle = q.casefold()
        items = [item for item in items if needle in str(item.get("app_id") or "").casefold()
                 or needle in str(item.get("name") or "").casefold()
                 or needle in str(item.get("purpose") or "").casefold()]
    if category:
        items = [item for item in items if str(item.get("category")) == category]
    if participation is not None:
        items = [item for item in items if item.get("declared_participation") == participation]
    if stale is not None:
        items = [item for item in items if item.get("any_stale") == stale]
    if has_error is not None:
        items = [item for item in items if item.get("has_error") == has_error]
    ids = [str(item.get("app_id")) for item in items if item.get("app_id")]
    duplicates = sorted({app_id for app_id in ids if ids.count(app_id) > 1})
    return {
        "available": True,
        "items": items,
        "total": len(items),
        "duplicate_app_ids": duplicates,
        "inventory": _inventory(session),
        "note": "Declared participation and independent qualification are separate fields. Unknown is not healthy.",
    }


@router.get("/applications/{app_id}")
def cac_application(app_id: str, session: Session = Depends(get_session)) -> dict:
    """Nine logical views for one application, each with provenance."""
    now = datetime.now(timezone.utc)
    records = _scan_manifests()
    entry = None
    for record in records:
        manifest = record.get("manifest") or {}
        if _app_id(manifest) == app_id:
            entry = _entry(record, session, now)
            break
    if entry is None:
        from fastapi import HTTPException

        raise HTTPException(status_code=404, detail=f"application not found in CAC catalogue: {app_id}")
    decl = entry["declaration"]
    obs = entry["observation"]
    qual = entry["qualification"]
    understanding = entry["understanding"]
    views = {
        "overview": {
            "application": decl["application"],
            "purpose": decl["application"].get("purpose"),
            "category": decl["application"].get("category"),
            "kind": decl["application"].get("kind"),
        },
        "capabilities": decl["capabilities"],
        "health": {
            "readiness": obs["readiness"],
            "dimensions": obs["dimensions"],
            "stale": obs["any_stale"],
            "problems": obs["problems"],
        },
        "activity": obs["activity"],
        "quality": decl.get("operations", {}),
        "problems": obs["problems"],
        "dependencies": obs["dependencies"],
        "evidence": {
            "declared": [
                {"capability": cap["id"], "evidence": cap["evidence"]}
                for cap in decl["capabilities"] if cap["evidence"]
            ],
            "qualification": qual,
            "source": obs["source"],
        },
        "cultivation": understanding,
    }
    return {
        "available": True,
        "app_id": app_id,
        "summary": _summary_item(entry),
        "views": views,
        "representations": {
            "declaration": decl,
            "observation": obs,
            "qualification": qual,
            "understanding": understanding,
        },
        "unsupported_views": [],
        "source_observation": entry.get("source_observation"),
        "note": "Every view states its provenance. Unavailable facts are left unknown, never fabricated.",
    }


@router.get("/capabilities")
def cac_capabilities(
    q: str = Query(default=""),
    side_effects: str = Query(default=""),
    app_id: str = Query(default=""),
    session: Session = Depends(get_session),
) -> dict:
    now = datetime.now(timezone.utc)
    rows: list[dict[str, Any]] = []
    for record in _scan_manifests():
        entry = _entry(record, session, now)
        for cap in (entry.get("declaration") or {}).get("capabilities", []):
            if app_id and entry.get("app_id") != app_id:
                continue
            if side_effects and cap.get("side_effects") != side_effects:
                continue
            if q:
                needle = q.casefold()
                haystack = " ".join(str(cap.get(key) or "") for key in ("id", "name", "description")).casefold()
                if needle not in haystack:
                    continue
            rows.append({**cap, "app_id": entry.get("app_id"), "app_name": entry.get("name")})
    return {"available": True, "items": rows, "total": len(rows),
            "note": "Qualified ids are <app_id>:<capability_id>; native ids are preserved."}


@router.get("/capabilities/search")
def cac_capability_search(q: str = Query(default=""), session: Session = Depends(get_session)) -> dict:
    return cac_capabilities(q=q, side_effects="", app_id="", session=session)


QUERY_KINDS = ("available", "stale", "blockers", "qualified", "governed", "capability")


@router.get("/query")
def cac_query(
    kind: str = Query(..., description="available|stale|blockers|qualified|governed|capability"),
    q: str = Query(default=""),
    session: Session = Depends(get_session),
) -> dict:
    """Deterministic question answering over the same catalogue representation.

    This is the read-only interface Stephanie consumes. It performs no model
    call and never invents an answer: missing information is reported as
    unknown.
    """
    if kind not in QUERY_KINDS:
        from fastapi import HTTPException

        raise HTTPException(status_code=422, detail=f"unknown query kind: {kind}")
    now = datetime.now(timezone.utc)
    entries = [_entry(record, session, now) for record in _scan_manifests()]
    items = [_summary_item(entry) for entry in entries]
    results: list[dict[str, Any]] = []
    answer = ""
    unknowns: list[str] = []
    if kind == "available":
        results = [item for item in items if item["readiness"] == "healthy"]
        answer = f"{len(results)} application(s) have a healthy readiness from current observations."
        unknowns = ["Availability requires fresh infrastructure, functional and operational observations."]
    elif kind == "stale":
        results = [item for item in items if item["any_stale"]]
        answer = f"{len(results)} application(s) have stale observations."
        unknowns = ["A stale observation is downgraded to unknown; it is not a current claim."]
    elif kind == "blockers":
        for entry in entries:
            problems = (entry.get("observation") or {}).get("problems") or []
            declared = ((entry.get("declaration") or {}).get("application") or {}).get("id")
            blockers = [p for p in problems if str(p.get("severity")) in ("medium", "high", "critical")]
            needs = (entry.get("understanding") or {}).get("blockers") or []
            if blockers or needs:
                results.append({"app_id": declared, "problems": blockers,
                                "declared_blockers": needs})
        answer = f"{len(results)} application(s) report blockers or material problems."
    elif kind == "qualified":
        results = [item for item in items if item["independent_qualification"] is not None]
        answer = (f"{len(results)} application(s) have an independent qualification; "
                  "the rest are unqualified.")
        unknowns = ["Self-reported conformance is never independent qualification."]
    elif kind == "governed":
        for entry in entries:
            for cap in ((entry.get("declaration") or {}).get("capabilities") or []):
                if cap.get("requires_approval") or cap.get("read_only") is False:
                    results.append({
                        "app_id": entry.get("app_id"),
                        "capability": cap.get("qualified_id"),
                        "side_effects": cap.get("side_effects"),
                        "requires_approval": True,
                    })
        answer = f"{len(results)} capability declaration(s) require explicit approval."
        unknowns = ["A declared capability is not execution authorisation."]
    elif kind == "capability":
        needle = q.casefold()
        for entry in entries:
            for cap in ((entry.get("declaration") or {}).get("capabilities") or []):
                haystack = " ".join(str(cap.get(k) or "") for k in ("id", "name", "description")).casefold()
                if not needle or needle in haystack:
                    results.append({"app_id": entry.get("app_id"),
                                    "capability": cap.get("qualified_id"),
                                    "side_effects": cap.get("side_effects"),
                                    "read_only": cap.get("read_only")})
        answer = f"{len(results)} matching capability declaration(s)."
    return {
        "available": True,
        "kind": kind,
        "question": q,
        "answer": answer,
        "results": results,
        "unknowns": unknowns,
        "provenance": "Derived from cultivation-app.json declarations and declared observation blocks.",
        "note": "Deterministic, read-only. No model call. Missing facts stay unknown.",
    }


@router.get("/dependencies")
def cac_dependencies(session: Session = Depends(get_session)) -> dict:
    """Evidence-grounded dependency projection with provenance per edge."""
    now = datetime.now(timezone.utc)
    nodes: dict[str, dict[str, Any]] = {}
    edges: list[dict[str, Any]] = []
    for record in _scan_manifests():
        entry = _entry(record, session, now)
        app_id = entry.get("app_id")
        if not app_id:
            continue
        nodes[app_id] = {"app_id": app_id, "name": entry.get("name"), "category": entry.get("category")}
        obs = entry.get("observation") or {}
        for dep in obs.get("dependencies") or []:
            if not isinstance(dep, dict):
                continue
            edges.append({
                "from": app_id,
                "to": str(dep.get("name") or ""),
                "kind": dep.get("kind") or "unknown",
                "required": bool(dep.get("required")),
                "status": dep.get("status") or "unknown",
                "provenance": f"health.dependencies in {entry.get('manifest_path')}",
                "verified": False,
                "notes": dep.get("notes"),
            })
        events = (entry.get("declaration") or {}).get("events") or {}
        for topic in events.get("consumes") or []:
            edges.append({
                "from": app_id, "to": str(topic), "kind": "event_subscription",
                "required": False, "status": "unknown",
                "provenance": f"events.consumes in {entry.get('manifest_path')}",
                "verified": False,
                "notes": "Subscription is not necessarily a required runtime dependency.",
            })
        for topic in events.get("emits") or []:
            edges.append({
                "from": app_id, "to": str(topic), "kind": "event_publication",
                "required": False, "status": "unknown",
                "provenance": f"events.emits in {entry.get('manifest_path')}",
                "verified": False,
                "notes": None,
            })
    # Graph facts without fabrication: only declared edges.
    adjacency: dict[str, set[str]] = {}
    for edge in edges:
        source = str(edge.get("from") or "")
        target = str(edge.get("to") or "")
        if source in nodes and target in nodes and source != target:
            adjacency.setdefault(source, set()).add(target)
    cycles = _find_cycles(adjacency)
    missing_required = [
        edge for edge in edges
        if edge.get("required") and edge.get("to") not in nodes
        and str(edge.get("status") or "unknown") != "available"
    ]
    return {
        "available": True,
        "nodes": list(nodes.values()),
        "edges": edges,
        "declared": len(edges),
        "verified": 0,
        "cycles": cycles,
        "missing_required": missing_required,
        "note": (
            "Edges are declared in manifests. None is independently verified here. "
            "Event subscription is not automatically a required runtime dependency."
        ),
    }


def _find_cycles(adjacency: dict[str, set[str]]) -> list[list[str]]:
    """Return dependency cycles among known application nodes (deterministic)."""
    cycles: list[list[str]] = []
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(node: str, stack: list[str]) -> None:
        if node in visiting:
            if node in stack:
                cycle = stack[stack.index(node):] + [node]
                if cycle not in cycles:
                    cycles.append(cycle)
            return
        if node in visited:
            return
        visiting.add(node)
        stack.append(node)
        for nxt in sorted(adjacency.get(node, set())):
            visit(nxt, stack)
        stack.pop()
        visiting.remove(node)
        visited.add(node)

    for node in sorted(adjacency):
        visit(node, [])
    return cycles


@router.get("/applications/{app_id}/evidence")
def cac_evidence(app_id: str, session: Session = Depends(get_session)) -> dict:
    detail = cac_application(app_id, session)
    return {"available": True, "app_id": app_id,
            "evidence": detail["views"]["evidence"],
            "provenance": "Declaration evidence is self-reported; qualification is not independently verified."}


@router.get("/applications/{app_id}/blockers")
def cac_blockers(app_id: str, session: Session = Depends(get_session)) -> dict:
    detail = cac_application(app_id, session)
    problems = detail["views"]["problems"]
    needs = detail["representations"]["understanding"].get("blockers") or []
    return {"available": True, "app_id": app_id, "problems": problems,
            "declared_blockers": needs, "note": "Blockers are declared or observed; none is inferred."}
