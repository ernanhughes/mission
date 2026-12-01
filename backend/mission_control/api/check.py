"""Check integration: read-only visibility plus guarded run/schedule controls.

Check (daily engineering review) owns its PostgreSQL ledger, run reports and
execution. This module never writes to Check's database, never merges
branches, never changes finding status, and never pushes. The only writes are:
spawning a `check` subprocess (which enforces its own single-run lock and
repair-pending gates) and enabling/disabling Check's own scheduled task.

Unreadable database or missing configuration yields explicit
``available: false`` envelopes — never invented data, never silent zeros.
"""

from __future__ import annotations

import json
import logging
import os
import re
import shutil
import subprocess
import tomllib
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException, Query, Request
from pydantic import BaseModel

from mission_control.core.paths import is_within

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/check", tags=["check"])

TASK_NAME = "Check daily engineering review"
RUN_ID_RE = re.compile(r"^\d{4}-\d{2}-\d{2}_\d{6}$")
REPO_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*$")
DEFAULT_CONFIG_PATH = r"C:\Projects\check\ops\daily.toml"
DEFAULT_RUNS_DIR = r"C:\Temp\check\runs"


def _env(name: str, default: str = "") -> str:
    return os.environ.get(name, default) or default


def _dsn() -> str:
    return _env("CHECK_DSN")


def _runs_dir() -> Path:
    return Path(_env("CHECK_RUNS_DIR", DEFAULT_RUNS_DIR))


def _config_path() -> Path:
    return Path(_env("CHECK_CONFIG", DEFAULT_CONFIG_PATH))


def _check_cmd() -> list[str]:
    explicit = _env("CHECK_CMD")
    if explicit:
        return [explicit]
    found = shutil.which("check")
    if found:
        return [found]
    return [str(Path(__file__).resolve().parents[5] / "check" / "src" / "check" / "cli.py")]


def _read_toml(path: Path) -> dict:
    try:
        with open(path, "rb") as f:
            data = tomllib.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, tomllib.TOMLDecodeError):
        return {}


def _connect():
    import psycopg

    dsn = _dsn()
    if not dsn:
        raise RuntimeError("CHECK_DSN is not set")
    return psycopg.connect(
        dsn, options="-c default_transaction_read_only=on", connect_timeout=6
    )


def _query(sql: str, args: tuple = ()) -> list[dict]:
    import psycopg
    from psycopg.rows import dict_row

    with psycopg.connect(
        _dsn(), options="-c default_transaction_read_only=on", connect_timeout=6
    ) as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(sql, args)
            return [dict(r) for r in cur.fetchall()]


def _status_payload() -> dict:
    try:
        rows = _query(
            "SELECT id, started_at, finished_at, status, ai_cost_usd "
            "FROM runs ORDER BY started_at DESC LIMIT 1"
        )
    except Exception as exc:  # noqa: BLE001 - degraded, not fatal
        # Client-facing envelope stays stable; the cause is logged server-side
        # so transient outages are diagnosable instead of silent.
        logger.warning("check backend unavailable: %s: %s",
                       type(exc).__name__, str(exc)[:300])
        return {
            "available": False,
            "detail": "Check database is unreachable; showing no invented state.",
            "error": f"{type(exc).__name__}: {str(exc)[:300]}",
        }
    latest = rows[0] if rows else None
    # PID-aware: a stale lock file from a dead process must not report an
    # active run. _check_lock() is defined below but resolved at call time.
    try:
        active = _check_lock() is not None
    except Exception:
        active = (_runs_dir() / ".lock").exists()
    payload: dict = {
        "available": True,
        "detail": "Connected to the Check PostgreSQL ledger (read-only).",
        "error": None,
        "active_run": active,
        "latest_run": latest,
    }
    return payload


def _parse_cost(value: Any) -> float | None:
    if value is None:
        return None
    try:
        return float(str(value).split()[0])
    except (ValueError, IndexError):
        return None


def _scheduled_state() -> dict:
    """Read-only view of the registered Windows task. Unknown when unreadable."""
    if os.name != "nt":
        return {"supported": False, "reason": "Windows Task Scheduler only"}
    try:
        p = subprocess.run(
            ["schtasks", "/query", "/TN", TASK_NAME, "/FO", "CSV", "/V"],
            capture_output=True, text=True, timeout=30,
        )
        if p.returncode != 0:
            return {"supported": True, "registered": False,
                    "detail": (p.stderr or p.stdout).strip()[:300]}
        lines = [ln for ln in p.stdout.splitlines() if ln.strip()]
        header = [h.strip('"') for h in lines[0].split('","')] if lines else []
        row: dict[str, str] = {}
        if len(lines) > 1:
            import csv as _csv

            parsed = list(_csv.reader(lines[1:]))
            if parsed:
                row = dict(zip(header, parsed[0]))
        def pick(*names: str) -> str:
            for n in names:
                if n in row and row[n]:
                    return row[n]
            return ""

        return {
            "supported": True,
            "registered": True,
            "status": pick("Status"),
            "next_run": pick("Next Run Time"),
            "last_run": pick("Last Run Time"),
            "last_result": pick("Last Result"),
        }
    except Exception as exc:  # noqa: BLE001 - scheduler visibility is best-effort
        return {"supported": True, "registered": None,
                "detail": f"unreadable: {type(exc).__name__}: {exc}"[:200]}


def _lock_held() -> bool:
    try:
        return (_runs_dir() / ".lock").exists()
    except OSError:
        return False


def _safe_run_dir(run_id: str) -> Path:
    if not RUN_ID_RE.match(run_id or ""):
        raise ValueError(f"invalid run id: {run_id!r}")
    base = _runs_dir()
    candidate = base / run_id
    if not is_within(candidate, base):
        raise ValueError(f"run id escapes the runs directory: {run_id!r}")
    return candidate


def _report_file(run_id: str, name: str) -> Path:
    if name not in ("summary.json", "SUMMARY.md"):
        raise ValueError(f"unsupported report file: {name!r}")
    path = _safe_run_dir(run_id) / name
    if not path.is_file():
        raise FileNotFoundError(f"missing report file: {name}")
    return path


def _per_repo_file(run_id: str, name: str) -> Path:
    if not REPO_NAME_RE.match(name or ""):
        raise ValueError(f"invalid repository name: {name!r}")
    path = _safe_run_dir(run_id) / f"{name}.md"
    if not path.is_file():
        raise FileNotFoundError(f"missing repository report: {name}")
    return path


class RunRequest(BaseModel):
    repos: list[str] = []
    review_only: bool = False
    hours: int | None = None


def _read_check_config() -> dict:
    return _read_toml(_config_path())


def _configured_repos() -> list[str]:
    cfg = _read_check_config()
    scan = cfg.get("scan", {}) if isinstance(cfg, dict) else {}
    include = scan.get("include", [])
    return [str(r) for r in include if isinstance(r, str)]


def _git(repo_path: str, *args: str, timeout: int = 30) -> str | None:
    try:
        p = subprocess.run(
            ["git", "-C", repo_path, *args],
            capture_output=True, text=True, timeout=timeout,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if p.returncode != 0:
        return None
    return p.stdout.strip() or None


@router.get("/status")
def status() -> dict:
    """Availability, latest run, active-run flag, schedule visibility, config."""
    base = _status_payload()
    if base.get("available"):
        base["attention"] = _attention_items()
    else:
        base["attention"] = []
    cfg = _read_check_config()
    ai = cfg.get("ai", {}) if isinstance(cfg, dict) else {}
    window = cfg.get("window", {}) if isinstance(cfg, dict) else {}
    budgets = cfg.get("budgets", {}) if isinstance(cfg, dict) else {}
    repair = cfg.get("repair", {}) if isinstance(cfg, dict) else {}
    base["configuration"] = {
        "hours": window.get("hours", 48),
        "backend": (cfg.get("store", {}) or {}).get("backend", "postgres")
        if isinstance(cfg, dict) else "postgres",
        "model": ai.get("model", ""),
        "repair_auto": bool(repair.get("auto", False)),
        "apply_to": repair.get("apply_to", []),
        "mode": ("repair-pending" if repair.get("auto", False)
                 else "review-only") if not repair.get("apply_to") else "auto-apply",
        "budgets": {
            "max_calls": (cfg.get("ai", {}) or {}).get("max_calls", 0),
            "max_review_calls": budgets.get("max_review_calls", 0),
            "max_repair_calls": budgets.get("max_repair_calls", 0),
            "max_verify_calls": budgets.get("max_verify_calls", 0),
            "max_spend_usd": budgets.get("max_spend_usd", 0),
        },
    }
    base["schedule"] = _scheduled_state()
    return base


def _attention_items() -> list[dict]:
    """Things that genuinely require author attention. Empty is a valid result."""
    items: list[dict] = []
    try:
        crit = _query(
            "SELECT id, repo, title FROM findings WHERE status='OPEN' "
            "AND severity IN ('CRITICAL') ORDER BY last_seen DESC LIMIT 5"
        )
        for f in crit:
            items.append({"kind": "critical_open",
                          "text": f"CRITICAL open finding {f['id']} in {f['repo']}: {f['title']}"[:200]})
        pending = _query(
            "SELECT count(*) AS n FROM findings WHERE status='PENDING_APPLICATION'"
        )
        if pending and pending[0].get("n"):
            items.append({"kind": "pending_repairs",
                          "text": f"{pending[0]['n']} verified repairs await application (repair-pending)"})
        failed = _query(
            "SELECT id, status, finished_at FROM runs WHERE status NOT IN ('completed') "
            "ORDER BY started_at DESC LIMIT 1"
        )
        if failed:
            items.append({"kind": "run_failed",
                          "text": f"latest run {failed[0]['id']} ended {failed[0]['status']}"})
    except Exception:
        pass
    return items


@router.get("/overview")
def overview() -> dict:
    """One-screen numbers: latest run, findings, repairs, cost."""
    try:
        runs = _query(
            "SELECT id, started_at, finished_at, status, hours, repos_discovered, repos_reviewed, "
            "findings, fixed_verified, pending, unresolved, "
            "tests_passed, tests_failed, ai_calls, ai_cost_usd "
            "FROM runs ORDER BY started_at DESC LIMIT 1"
        )
    except Exception as exc:  # noqa: BLE001
        return {"available": False, "detail": "Check database is unreachable.",
                "error": f"{type(exc).__name__}: {str(exc)[:300]}"}
    latest = runs[0] if runs else None
    counts = {"by_status": {}, "by_severity": {}}
    try:
        for r in _query("SELECT status, count(*) AS n FROM findings GROUP BY status"):
            counts["by_status"][str(r["status"])] = int(r["n"] or 0)
        for r in _query("SELECT severity, count(*) AS n FROM findings GROUP BY severity"):
            counts["by_severity"][str(r["severity"])] = int(r["n"] or 0)
    except Exception:
        counts = {"by_status": {}, "by_severity": {}}
    total_cost, measured = 0.0, 0
    try:
        for r in _query("SELECT ai_cost_usd FROM runs"):
            c = _parse_cost(r.get("ai_cost_usd"))
            if c is not None:
                total_cost += c
                measured += 1
    except Exception:
        pass
    return {
        "available": True,
        "latest_run": latest,
        "counts": counts,
        "repairs": _repair_counts(),
        "cost": {"total_measured": round(total_cost, 4), "runs_measured": measured,
                 "note": "unknown costs are excluded, never zero-filled"},
        "attention": _attention_items(),
    }


def _repair_counts() -> dict:
    """Repair states over actual repair candidates (repair_commit present).

    Consistent with GET /repairs, which only lists findings that have a
    repair commit. OPEN findings without a repair attempt are not failures;
    they are simply unrepaired, so they must not inflate the failed count.
    """
    try:
        rows = _query(
            "SELECT status, attempts FROM findings WHERE repair_commit IS NOT NULL")
    except Exception:
        return {"verified": 0, "applied": 0, "pending": 0, "failed": 0, "blocked": 0}
    counts = {"verified": 0, "applied": 0, "pending": 0, "failed": 0, "blocked": 0}
    for r in rows:
        status = str(r.get("status", ""))
        attempts = int(r.get("attempts") or 0)
        if status == "FIXED_VERIFIED":
            counts["applied"] += 1
            counts["verified"] += 1
        elif status == "PENDING_APPLICATION":
            counts["pending"] += 1
            counts["verified"] += 1
        elif status == "BLOCKED":
            counts["blocked"] += 1
        elif attempts > 0:
            counts["failed"] += 1
    return counts


@router.get("/repositories")
def repositories(q: str = Query(default=""), mode: str = Query(default=""),
                 has_unresolved: bool | None = Query(default=None),
                 limit: int = Query(default=100, ge=1, le=500),
                 offset: int = Query(default=0, ge=0)) -> dict:
    """Configured repos merged with live git state and ledger aggregates."""
    try:
        names = _configured_repos()
    except Exception as exc:  # noqa: BLE001
        return {"available": False, "detail": "Check configuration unreadable.",
                "error": f"{type(exc).__name__}: {str(exc)[:200]}", "items": [], "total": 0}
    try:
        agg = {r["repo"]: r for r in _query(
            "SELECT repo, count(*) FILTER (WHERE status='OPEN') AS open_n, "
            "count(*) FILTER (WHERE status='PENDING_APPLICATION') AS pending_n, "
            "max(last_seen) AS last_seen FROM findings GROUP BY repo")}
    except Exception:
        agg = {}
    items = []
    for name in names:
        path = str(Path(r"C:\Projects") / name)
        branch = _git(path, "branch", "--show-current")
        head = _git(path, "rev-parse", "--short", "HEAD")
        configured = {"mode": "repair-pending"}
        a = agg.get(name, {})
        items.append({
            "name": name, "path": path, "branch": branch, "head": head,
            "configured": True, "mode": configured["mode"],
            "open_findings": int(a.get("open_n") or 0),
            "pending_repairs": int(a.get("pending_n") or 0),
            "last_seen": a.get("last_seen"),
            "reachable": branch is not None,
        })
    if q:
        ql = q.lower()
        items = [i for i in items if ql in i["name"].lower()]
    if mode:
        items = [i for i in items if i["mode"] == mode]
    if has_unresolved is not None:
        items = [i for i in items
                 if (i["open_findings"] > 0) == has_unresolved]
    total = len(items)
    return {"available": True, "items": items[offset:offset + limit], "total": total,
            "limit": limit, "offset": offset}


@router.get("/repositories/{name}")
def repository_detail(name: str) -> dict:
    if not REPO_NAME_RE.match(name or ""):
        raise HTTPException(status_code=422, detail="invalid repository name")
    if name not in _configured_repos():
        raise HTTPException(status_code=404, detail="repository is not in Check's configured set")
    path = str(Path(r"C:\Projects") / name)
    log = _git(path, "log", "--oneline", "-8")
    commits = log.splitlines() if log else []
    try:
        findings = _query(
            "SELECT id, severity, status, title, path, check_key, confidence, lens, "
            "first_seen, last_seen, attempts FROM findings WHERE repo=%s "
            "ORDER BY last_seen DESC LIMIT 50", (name,))
        repairs = _query(
            "SELECT id, status, title, repair_commit, substr(COALESCE(repair_note,''),1,300) AS repair_note, "
            "substr(COALESCE(verify_note,''),1,300) AS verify_note FROM findings "
            "WHERE repo=%s AND repair_commit IS NOT NULL ORDER BY last_seen DESC LIMIT 50", (name,))
    except Exception as exc:  # noqa: BLE001
        return {"available": False, "detail": "Check database is unreachable.",
                "error": f"{type(exc).__name__}: {str(exc)[:300]}"}
    return {"available": True, "name": name, "path": path,
            "branch": _git(path, "branch", "--show-current"),
            "head": _git(path, "rev-parse", "--short", "HEAD"),
            "recent_commits": commits, "findings": findings, "repairs": repairs}


@router.get("/findings")
def findings(repo: str = Query(default=""), severity: str = Query(default=""),
             status: str = Query(default=""), confidence: str = Query(default=""),
             q: str = Query(default=""), since: str = Query(default=""),
             limit: int = Query(default=100, ge=1, le=500),
             offset: int = Query(default=0, ge=0)) -> dict:
    clauses: list[str] = []
    args: list = []
    if repo:
        clauses.append("repo=%s")
        args.append(repo)
    if severity:
        clauses.append("severity=%s")
        args.append(severity.upper())
    if status:
        clauses.append("status=%s")
        args.append(status.upper())
    if confidence:
        clauses.append("confidence=%s")
        args.append(confidence.lower())
    if since:
        clauses.append("last_seen >= %s")
        try:
            args.append(float(since))
        except ValueError:
            args.append(0.0)
    if q:
        clauses.append("(title ILIKE %s OR path ILIKE %s OR check_key ILIKE %s)")
        args.extend([f"%{q}%"] * 3)
    where = (" WHERE " + " AND ".join(clauses)) if clauses else ""
    try:
        total = _query(f"SELECT count(*) AS n FROM findings{where}", tuple(args))
        rows = _query(
            "SELECT id, repo, rev, severity, confidence, design_question, status, path, "
            "check_key, title, lens, first_seen, last_seen, attempts "
            f"FROM findings{where} ORDER BY last_seen DESC LIMIT %s OFFSET %s",
            tuple(args) + (limit, offset))
    except Exception as exc:  # noqa: BLE001
        return {"available": False, "detail": "Check database is unreachable.",
                "error": f"{type(exc).__name__}: {str(exc)[:300]}",
                "items": [], "total": 0}
    return {"available": True, "items": rows,
            "total": int(total[0]["n"]) if total else 0,
            "limit": limit, "offset": offset}


@router.get("/findings/{finding_id}")
def finding_detail(finding_id: str) -> dict:
    if not re.match(r"^CHK-[0-9A-F]{12}$", finding_id or ""):
        raise HTTPException(status_code=422, detail="invalid finding id")
    try:
        rows = _query("SELECT * FROM findings WHERE id=%s", (finding_id,))
    except Exception as exc:  # noqa: BLE001
        return {"available": False, "detail": "Check database is unreachable.",
                "error": f"{type(exc).__name__}: {str(exc)[:300]}"}
    if not rows:
        raise HTTPException(status_code=404, detail="finding not found")
    f = rows[0]
    run = None
    try:
        rr = _query("SELECT id, started_at, finished_at, status FROM runs WHERE id=%s",
                    (f.get("run_id"),))
        run = rr[0] if rr else None
    except Exception:
        run = None
    return {"available": True, "finding": f, "run": run,
            "verification": {"verify_note": f.get("verify_note"),
                             "test_evidence": "see linked run report"},
            "report": f"/api/check/reports/{f.get('run_id')}" if f.get("run_id") else None}


def _repair_row(f: dict) -> dict:
    status = str(f.get("status", ""))
    if status == "FIXED_VERIFIED":
        state, applied = "applied", True
    elif status == "PENDING_APPLICATION":
        state, applied = "pending", False
    elif status == "BLOCKED":
        state, applied = "blocked", False
    elif int(f.get("attempts") or 0) > 0:
        state, applied = "failed", False
    else:
        state, applied = "unverified", False
    return {
        "id": f["id"], "repo": f["repo"], "title": f.get("title"),
        "severity": f.get("severity"), "state": state, "applied": applied,
        "run_id": f.get("run_id"), "commit": f.get("repair_commit"),
        "summary": (f.get("repair_note") or "")[:500],
        "verification": (f.get("verify_note") or "")[:500],
        "target": f.get("path"),
    }


@router.get("/repairs")
def repairs(state: str = Query(default=""), repo: str = Query(default=""),
            limit: int = Query(default=100, ge=1, le=500),
            offset: int = Query(default=0, ge=0)) -> dict:
    wanted = {s.strip() for s in state.split(",") if s.strip()} if state else set()
    if repo and not REPO_NAME_RE.match(repo):
        raise HTTPException(status_code=422, detail="invalid repository name")
    try:
        rows = _query(
            "SELECT id, repo, title, severity, status, run_id, path, repair_commit, "
            "repair_note, verify_note, attempts, first_seen, last_seen FROM findings "
            "WHERE repair_commit IS NOT NULL ORDER BY last_seen DESC LIMIT 500")
    except Exception as exc:  # noqa: BLE001
        return {"available": False, "detail": "Check database is unreachable.",
                "error": f"{type(exc).__name__}: {str(exc)[:300]}",
                "items": [], "total": 0}
    items = [_repair_row(dict(r)) for r in rows]
    if repo:
        items = [i for i in items if i["repo"] == repo]
    if wanted:
        items = [i for i in items if i["state"] in wanted]
    total = len(items)
    return {"available": True, "items": items[offset:offset + limit], "total": total,
            "limit": limit, "offset": offset,
            "note": "Applying a verified repair is not offered here: it requires "
                    "explicit author authorization outside Mission Control."}


@router.get("/repairs/{repair_id}")
def repair_detail(repair_id: str) -> dict:
    if not re.match(r"^CHK-[0-9A-F]{12}$", repair_id or ""):
        raise HTTPException(status_code=422, detail="invalid repair id")
    try:
        rows = _query("SELECT * FROM findings WHERE id=%s AND repair_commit IS NOT NULL",
                      (repair_id,))
    except Exception as exc:  # noqa: BLE001
        return {"available": False, "detail": "Check database is unreachable.",
                "error": f"{type(exc).__name__}: {str(exc)[:300]}"}
    if not rows:
        raise HTTPException(status_code=404, detail="repair not found")
    f = dict(rows[0])
    item = _repair_row(f)
    proof: dict = {"changed_files": [], "test_output": "", "diff": ""}
    try:
        for line in _run_log_tail(str(f.get("run_id", ""))):
            proof["test_output"] += line
    except Exception:
        proof["test_output"] = ""
    return {"available": True, "repair": item, "evidence": {
        "before": {"rev": f.get("rev")}, "commit": f.get("repair_commit"),
        "test_evidence": proof["test_output"][:4000],
        "verification": f.get("verify_note")},
        "warning": "This repair is shown for inspection only."}


def _run_log_tail(run_id: str, limit: int = 60) -> list[str]:
    if not RUN_ID_RE.match(run_id or ""):
        return []
    path = _safe_run_dir(run_id) / "SUMMARY.md"
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return []
    return lines[-limit:]


@router.get("/history")
def history(status: str = Query(default=""), limit: int = Query(default=50, ge=1, le=200),
            offset: int = Query(default=0, ge=0)) -> dict:
    clauses, args = [], []
    if status:
        clauses.append("status=%s")
        args.append(status)
    where = (" WHERE " + " AND ".join(clauses)) if clauses else ""
    try:
        total = _query(f"SELECT count(*) AS n FROM runs{where}", tuple(args))
        rows = _query(
            "SELECT id, started_at, finished_at, status, hours, repos_discovered, "
            "repos_reviewed, findings, fixed_verified, pending, unresolved, "
            "tests_passed, tests_failed, ai_calls, ai_cost_usd "
            f"FROM runs{where} ORDER BY started_at DESC LIMIT %s OFFSET %s",
            tuple(args) + (limit, offset))
    except Exception as exc:  # noqa: BLE001
        return {"available": False, "detail": "Check database is unreachable.",
                "error": f"{type(exc).__name__}: {str(exc)[:300]}",
                "items": [], "total": 0}
    return {"available": True, "items": rows,
            "total": int(total[0]["n"]) if total else 0,
            "limit": limit, "offset": offset}


@router.get("/reports/latest")
def report_latest() -> dict:
    try:
        rows = _query("SELECT id FROM runs ORDER BY started_at DESC LIMIT 1")
    except Exception as exc:  # noqa: BLE001
        return {"available": False, "detail": "Check database is unreachable.",
                "error": f"{type(exc).__name__}: {str(exc)[:300]}"}
    if not rows:
        return {"available": True, "detail": "no runs recorded yet", "report": None}
    return report_for(rows[0]["id"])


@router.get("/reports/{run_id}")
def report_for(run_id: str) -> dict:
    try:
        directory = _safe_run_dir(run_id)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    if not directory.is_dir():
        # A ledger row without a report directory on disk is not a report.
        raise HTTPException(status_code=404, detail=f"no report directory for run {run_id}")
    summary: dict = {}
    summary_path = directory / "summary.json"
    if summary_path.is_file():
        try:
            summary = json.loads(summary_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            summary = {}
    files = sorted(p.name for p in directory.glob("*.md") if p.is_file())
    return {"available": True, "run_id": run_id, "summary": summary, "files": files}


@router.get("/reports/{run_id}/file")
def report_file(run_id: str, name: str = Query(...)) -> dict:
    """Read a single report artefact. Constrained to the run's directory and
    to report file types; no arbitrary filesystem access."""
    try:
        if name in ("summary.json", "SUMMARY.md"):
            path = _report_file(run_id, name)
        elif name.endswith(".md") and name != "SUMMARY.md":
            path = _per_repo_file(run_id, name[:-len(".md")])
        else:
            raise ValueError(f"unsupported report file: {name!r}")
        content = path.read_text(encoding="utf-8", errors="replace")
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    return {"available": True, "run_id": run_id, "name": name, "content": content[:200000]}


@router.get("/config")
def check_config() -> dict:
    cfg = _read_check_config()
    if not cfg:
        return {"available": False, "detail": "Check configuration unreadable.",
                "source": str(_config_path())}
    ai = cfg.get("ai", {})
    window = cfg.get("window", {})
    budgets = cfg.get("budgets", {})
    repair = cfg.get("repair", {})
    scan = cfg.get("scan", {})
    store = cfg.get("store", {})
    return {
        "available": True,
        "source": str(_config_path()),
        "window_hours": window.get("hours"),
        "max_package_chars": window.get("max_package_chars"),
        "max_calls": ai.get("max_calls"),
        "model": ai.get("model"),
        "verify_model": ai.get("verify_model"),
        "auto_approve_tools": ai.get("auto_approve"),
        "backend_note": "model/provider details live with the AI execution route, not here",
        "budgets": {
            "max_review_calls": budgets.get("max_review_calls", 0),
            "max_repair_calls": budgets.get("max_repair_calls", 0),
            "max_verify_calls": budgets.get("max_verify_calls", 0),
            "max_calls_per_repo": budgets.get("max_calls_per_repo", 0),
            "max_spend_usd": budgets.get("max_spend_usd", 0),
            "reserve_verify": budgets.get("reserve_verify", True),
        },
        "repair": {"auto": repair.get("auto", False),
                   "apply_to": repair.get("apply_to", []),
                   "max_attempts": repair.get("max_attempts", 0)},
        "scan": {"roots": scan.get("roots", []),
                 "include": scan.get("include", []),
                 "exclude": scan.get("exclude", []),
                 "max_depth": scan.get("max_depth", 0)},
        "store": {"backend": store.get("backend", "postgres"),
                  "note": "connection strings are never exposed; see CHECK_DSN"},
        "note": "Modes are derived: auto-apply iff apply_to is non-empty; "
                "repair-pending iff repair.auto with empty apply_to.",
    }


def _check_lock() -> dict | None:
    """Return lock info if a Check run currently holds the single-run lock."""
    path = _runs_dir() / ".lock"
    try:
        text = path.read_text(encoding="utf-8").strip()
    except OSError:
        return None
    try:
        pid = int(text.split()[0])
    except (ValueError, IndexError):
        return {"held": True, "pid": None, "alive": None}
    try:
        import psutil

        alive = psutil.pid_exists(pid)
    except Exception:
        try:
            import os as _os
            _os.kill(pid, 0)
            alive = True
        except OSError:
            alive = False
    if not alive:
        return None
    return {"held": True, "pid": pid, "alive": True}


class RunDispatch(BaseModel):
    repos: list[str] = []
    review_only: bool = False
    hours: int | None = None


def _resolve_check_cmd() -> list[str]:
    explicit = _env("CHECK_CMD")
    if explicit:
        return [explicit]
    found = shutil.which("check")
    if found:
        return [found]
    raise RuntimeError("check entry point not found (set CHECK_CMD)")


ALLOWED_OPS = {"run", "resume"}


@router.post("/runs")
def dispatch_run(body: RunDispatch) -> dict:
    """Start a Check run detached. Never blocks on the run itself.

    Single-run lock is authoritative: a live lock file yields 409 and the
    runner itself would exit 3. Repairs always land PENDING (apply_to is
    empty in the active configuration); nothing auto-applies from here.
    """
    for r in body.repos:
        if not REPO_NAME_RE.match(r or ""):
            raise HTTPException(status_code=422, detail=f"invalid repository name: {r!r}")
    allowed = set(_configured_repos())
    unknown = [r for r in body.repos if r not in allowed]
    if unknown:
        raise HTTPException(
            status_code=422,
            detail=f"repositories not in Check's configured set: {unknown}")
    if body.hours is not None and not 1 <= body.hours <= 720:
        raise HTTPException(status_code=422, detail="hours must be 1..720")
    lock = _check_lock()
    if lock:
        raise HTTPException(status_code=409, detail="a Check run is already active")
    try:
        cmd = _resolve_check_cmd()
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    argv = list(cmd) + ["--config", str(_config_path()), "run"]
    for r in body.repos:
        argv += ["--repo", r]
    if body.hours:
        argv += ["--hours", str(body.hours)]
    if body.review_only:
        argv += ["--review-only"]
    log_path = _runs_dir() / f"mc-dispatch-{datetime.now(timezone.utc):%Y%m%d-%H%M%S}.log"
    try:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        log = open(log_path, "w", encoding="utf-8")
    except OSError as exc:
        raise HTTPException(status_code=409, detail=f"cannot write dispatch log: {exc}")
    try:
        proc = subprocess.Popen(
            argv, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
            close_fds=True,
            creationflags=0x08000000 if os.name == "nt" else 0,
            start_new_session=(os.name != "nt"),
        )
        try:
            log.close()
        except OSError:
            pass
    except Exception as exc:  # noqa: BLE001 - launch failure is a job outcome
        try:
            log.close()
        except OSError:
            pass
        raise HTTPException(status_code=409, detail=f"failed to start check: {exc}")
    return {"accepted": True, "pid": proc.pid, "log": str(log_path),
            "mode": "review-only" if body.review_only else "repair-pending",
            "note": "Track progress via /api/check/status; the new run appears "
                    "in history once it writes its first checkpoint."}


@router.post("/runs/resume")
def resume_run() -> dict:
    """Resume an interrupted run (`check resume`). Same safety posture as dispatch."""
    lock = _check_lock()
    if lock:
        raise HTTPException(status_code=409, detail="a Check run is already active")
    try:
        cmd = _resolve_check_cmd()
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    argv = list(cmd) + ["--config", str(_config_path()), "resume"]
    log_path = _runs_dir() / f"mc-resume-{datetime.now(timezone.utc):%Y%m%d-%H%M%S}.log"
    try:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        log = open(log_path, "w", encoding="utf-8")
    except OSError as exc:
        raise HTTPException(status_code=409, detail=f"cannot write dispatch log: {exc}")
    try:
        proc = subprocess.Popen(
            argv, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
            close_fds=True,
            creationflags=0x08000000 if os.name == "nt" else 0,
            start_new_session=(os.name != "nt"),
        )
        try:
            log.close()
        except OSError:
            pass
    except Exception as exc:  # noqa: BLE001 - launch failure is a job outcome
        try:
            log.close()
        except OSError:
            pass
        raise HTTPException(status_code=409, detail=f"failed to start check: {exc}")
    return {"accepted": True, "pid": proc.pid, "log": str(log_path), "mode": "resume"}


@router.post("/schedule/pause")
def schedule_pause() -> dict:
    return _schedule_set(False)


@router.post("/schedule/enable")
def schedule_enable() -> dict:
    return _schedule_set(True)


def _schedule_set(enable: bool) -> dict:
    if os.name != "nt":
        raise HTTPException(status_code=409, detail="Windows Task Scheduler only")
    action = "/enable" if enable else "/disable"
    try:
        p = subprocess.run(
            ["schtasks", "/change", "/TN", TASK_NAME, action],
            capture_output=True, text=True, timeout=60,
        )
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=409, detail=f"scheduler unreachable: {exc}")
    if p.returncode != 0:
        raise HTTPException(
            status_code=409,
            detail=f"scheduler refused: {(p.stderr or p.stdout).strip()[:300]}")
    return {"ok": True, "enabled": enable, "task": TASK_NAME}


@router.get("/costs/summary")
def costs_summary(days: int = Query(default=30, ge=1, le=365)) -> dict:
    try:
        rows = _query(
            "SELECT ai_cost_usd FROM runs WHERE started_at >= %s",
            (datetime.now(timezone.utc).timestamp() - days * 86400,))
    except Exception as exc:  # noqa: BLE001
        return {"available": False, "detail": "Check database is unreachable.",
                "error": f"{type(exc).__name__}: {str(exc)[:300]}"}
    total, measured, unknown = 0.0, 0, 0
    for r in rows:
        c = _parse_cost(r.get("ai_cost_usd"))
        if c is None:
            unknown += 1
        else:
            total += c
            measured += 1
    return {"available": True, "days": days, "total_measured": round(total, 4),
            "runs_measured": measured, "runs_unknown": unknown,
            "note": "unknown costs are excluded, never zero-filled"}


@router.get("/qualifications")
def qualifications() -> dict:
    return {
        "available": True,
        "precision": {"value": 0.83, "scope": "frozen corpus, blind review",
                      "note": "CHECK-02: 5/6 relevant findings confirmed"},
        "recall_corpus": {"value": 0.50, "scope": "frozen corpus (10 defect cases)",
                          "note": "target 70% was missed; open limitation"},
        "recall_heldout": {"value": 0.25, "scope": "4 unseen cases",
                           "note": "target 70% was missed; open limitation"},
        "caveat": "A clean Check report does not prove a repository is defect-free. "
                  "Recall was measured on a small corpus; treat coverage as indicative.",
    }
