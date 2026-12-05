"""Check integration: operational visibility over Check's own ledger.

Check (daily engineering review) owns its PostgreSQL ledger, reports, repair
worktrees, AI usage and single-run lock. Mission Control is an interface:

* read-only SQL over Check's schema, using short read-only transactions;
* report files read from Check's configured run directory only;
* writes are limited to starting Check's own CLI, enabling/disabling Check's
  one registered Windows task, and (for safe, non-authority settings) asking
  Check's own ``config set`` command to update its TOML.

There is deliberately no repair-apply endpoint, no finding-status editor and no
branch operation here. Check's application gates stay authoritative.
"""

from __future__ import annotations

import csv
import json
import logging
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import tomllib
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from mission_control.activity.service import record_activity
from mission_control.api.deps import get_session
from mission_control.core.paths import is_within

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/check", tags=["check"])

TASK_NAME = "Check daily engineering review"
DEFAULT_CONFIG_PATH = r"C:\Projects\check\ops\daily.toml"
DEFAULT_RUNS_DIR = r"C:\Temp\check\runs"

RUN_ID_RE = re.compile(r"^\d{4}-\d{2}-\d{2}_\d{6}$")
FINDING_ID_RE = re.compile(r"^CHK-[0-9A-F]{12}$")
REPO_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*$")

FINDING_STATUSES = (
    "OPEN",
    "PENDING_APPLICATION",
    "FIXED_UNVERIFIED",
    "FIXED_VERIFIED",
    "BLOCKED",
    "STALE",
)
SEVERITIES = ("CRITICAL", "HIGH", "MEDIUM", "LOW")
CONFIDENCES = ("high", "medium", "low")
REPAIR_STATES = ("pending", "applied", "unverified", "failed", "blocked", "verified", "all")
SAFE_CONFIG_FIELDS = {
    "window.hours": "int",
    "window.max_package_chars": "int",
    "ai.max_calls": "int",
    "ai.timeout": "int",
    "run.timeout": "int",
    "budgets.max_review_calls": "int",
    "budgets.max_repair_calls": "int",
    "budgets.max_verify_calls": "int",
    "budgets.max_calls_per_repo": "int",
    "budgets.max_spend_usd": "number",
    "repair.max_attempts": "int",
}

_DISPATCH_LOCK = threading.Lock()
_DISPATCH_RESERVED_UNTIL = 0.0
_DISPATCH_SUBMITTED_AT = 0.0
_REPO_CACHE: dict[str, Any] = {"key": None, "expires": 0.0, "paths": {}}
_GIT_CACHE: dict[str, tuple[float, dict]] = {}


# --------------------------------------------------------------------------- basics


def _env(name: str, default: str = "") -> str:
    return os.environ.get(name, default) or default


def _dsn() -> str:
    return _env("CHECK_DSN")


def _config_path() -> Path:
    return Path(_env("CHECK_CONFIG", DEFAULT_CONFIG_PATH))


def _read_toml(path: Path) -> dict:
    try:
        with open(path, "rb") as handle:
            data = tomllib.load(handle)
        return data if isinstance(data, dict) else {}
    except (OSError, tomllib.TOMLDecodeError):
        return {}


def _read_config() -> dict:
    return _read_toml(_config_path())


def _section(cfg: dict, name: str) -> dict:
    value = cfg.get(name, {})
    return value if isinstance(value, dict) else {}


def _runs_dir() -> Path:
    explicit = _env("CHECK_RUNS_DIR")
    if explicit:
        return Path(explicit)
    configured = _section(_read_config(), "run").get("dir")
    if isinstance(configured, str) and configured.strip():
        return Path(configured)
    return Path(DEFAULT_RUNS_DIR)


def _scan_config() -> dict:
    return _section(_read_config(), "scan")


def _configured_repos(cfg: dict | None = None) -> list[str]:
    cfg = _read_config() if cfg is None else cfg
    scan = _section(cfg, "scan")
    include = [str(item).strip() for item in scan.get("include", []) if str(item).strip()]
    excluded = {str(item) for item in scan.get("exclude", []) if isinstance(item, str)}
    inactive = {str(item) for item in scan.get("inactive", []) if isinstance(item, str)}
    if include:
        return [name for name in include if name not in excluded and name not in inactive]
    discovered = _repo_paths()
    return sorted(name for name in discovered if name not in excluded and name not in inactive)


def _mode(cfg: dict, repo: str | None = None) -> str:
    repair = _section(cfg, "repair")
    if not bool(repair.get("auto", False)):
        return "review-only"
    apply_to = repair.get("apply_to", [])
    if isinstance(apply_to, list) and repo and repo in {str(item) for item in apply_to}:
        return "auto-apply"
    if isinstance(apply_to, list) and apply_to and repo is None and len(apply_to) > 0:
        return "auto-apply"
    return "repair-pending"


def _safe_error(exc: BaseException) -> str:
    text = f"{type(exc).__name__}: {exc}"
    dsn = _dsn()
    if dsn:
        text = text.replace(dsn, "<CHECK_DSN>")
    text = re.sub(r"(?i)(password\s*=\s*)[^\s]+", r"\1***", text)
    return text[:400]


def _unavailable(detail: str, exc: BaseException | None = None) -> dict:
    if exc is not None:
        logger.warning("check backend unavailable: %s", _safe_error(exc))
    payload: dict[str, Any] = {
        "available": False,
        "detail": detail,
        "error": _safe_error(exc) if exc is not None else None,
    }
    return payload


def _audit(session: Session, *, title: str, detail: str, source_id: str | None = None,
           metadata: dict[str, Any] | None = None) -> None:
    """Record an operational action through Mission Control's activity trail.

    Check's action has already succeeded at this point; an audit-write failure
    is logged and must not turn a completed dispatch/configuration change into
    a false error response.
    """
    try:
        record_activity(
            session,
            event_type="integration_action",
            title=title,
            detail=detail,
            source="check",
            source_id=source_id,
            metadata={"integration": "check", **(metadata or {})},
            provenance="user",
        )
        session.commit()
    except Exception as exc:  # noqa: BLE001 - audit is additive
        try:
            session.rollback()
        except Exception:
            pass
        logger.warning("check audit write failed: %s", _safe_error(exc))


def _connect():
    import psycopg

    dsn = _dsn()
    if not dsn:
        raise RuntimeError("CHECK_DSN is not set")
    return psycopg.connect(
        dsn,
        options="-c default_transaction_read_only=on -c statement_timeout=8000",
        connect_timeout=6,
        application_name="mission-control-check",
    )


def _query(sql: str, args: tuple | list = ()) -> list[dict]:
    from psycopg.rows import dict_row

    with _connect() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(sql, tuple(args))
            return [dict(row) for row in cur.fetchall()]


def _ts(value: Any) -> float | None:
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _as_int(value: Any, default: int | None = 0) -> int | None:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _bool(value: Any) -> bool:
    return bool(value) and str(value).lower() not in ("0", "false", "none")


def _cost_info(value: Any) -> dict:
    """Parse Check's honest cost string. Unknown stays unknown (never zero)."""
    raw = None if value is None else str(value)
    if raw is None or not raw.strip() or raw.strip().lower() in ("unknown", "n/a", "none"):
        return {"raw": raw, "usd": None, "measured": False, "agent_steps": None}
    match = re.match(r"^\s*([0-9]+(?:\.[0-9]+)?)", raw)
    if not match:
        return {"raw": raw, "usd": None, "measured": False, "agent_steps": None}
    try:
        usd = float(match.group(1))
    except ValueError:
        return {"raw": raw, "usd": None, "measured": False, "agent_steps": None}
    steps_match = re.search(r"over\s+(\d+)\s+agent", raw, re.IGNORECASE)
    return {
        "raw": raw,
        "usd": usd,
        "measured": True,
        "agent_steps": int(steps_match.group(1)) if steps_match else None,
    }


def _run_view(row: dict | None) -> dict | None:
    if not row:
        return None
    data = dict(row)
    started = _ts(data.get("started_at"))
    finished = _ts(data.get("finished_at"))
    duration = None
    if started is not None and finished is not None and finished >= started:
        duration = round(finished - started, 1)
    data["duration_s"] = duration
    data["cost"] = _cost_info(data.get("ai_cost_usd"))
    return data


def _summary_number(summary: dict, key: str, fallback: Any) -> Any:
    value = summary.get(key)
    return fallback if value is None else value


# ----------------------------------------------------------------- repository access


def _discover_repo_paths() -> dict[str, str]:
    scan = _scan_config()
    roots = [str(item) for item in scan.get("roots", []) if isinstance(item, str)]
    excluded = {str(item) for item in scan.get("exclude_dirs", []) if isinstance(item, str)}
    try:
        max_depth = int(scan.get("max_depth", 2))
    except (TypeError, ValueError):
        max_depth = 2
    key = (tuple(roots), tuple(sorted(excluded)), max_depth)
    now = time.time()
    if _REPO_CACHE.get("key") == key and float(_REPO_CACHE.get("expires", 0)) > now:
        return dict(_REPO_CACHE.get("paths", {}))
    found: dict[str, str] = {}
    for root in roots:
        root_path = Path(root)
        if not root_path.is_dir():
            continue
        if (root_path / ".git").exists():
            found.setdefault(root_path.name, str(root_path))
        for dirpath, dirnames, _ in os.walk(root_path):
            try:
                rel = Path(dirpath).relative_to(root_path)
            except ValueError:
                continue
            depth = 0 if str(rel) == "." else len(rel.parts)
            dirnames[:] = [name for name in dirnames if name not in excluded]
            if depth >= max_depth:
                dirnames[:] = []
                continue
            for name in list(dirnames):
                candidate = Path(dirpath) / name
                if (candidate / ".git").exists():
                    found.setdefault(name, str(candidate))
                    dirnames.remove(name)
    # Configured names whose directory was not under a scan root are still
    # addressable, but their reachability is reported honestly.
    include = [str(item) for item in scan.get("include", []) if isinstance(item, str)]
    for name in include:
        if name in found:
            continue
        for root in roots:
            candidate = Path(root) / name
            if candidate.is_dir():
                found[name] = str(candidate)
                break
    _REPO_CACHE.update({"key": key, "expires": now + 20, "paths": found})
    return found


def _repo_paths(force: bool = False) -> dict[str, str]:
    if force:
        _REPO_CACHE["expires"] = 0
    return _discover_repo_paths()


def _repo_path(name: str) -> str | None:
    if not REPO_NAME_RE.match(name or ""):
        return None
    return _repo_paths().get(name)


def _git(repo_path: str | None, *args: str, timeout: int = 8) -> str | None:
    if not repo_path:
        return None
    try:
        result = subprocess.run(
            ["git", "-C", repo_path, *args],
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode != 0:
        return None
    return result.stdout.strip() or None


def _git_info(name: str, *, force: bool = False) -> dict:
    path = _repo_path(name)
    cached = _GIT_CACHE.get(name)
    if not force and cached and cached[0] > time.time():
        return dict(cached[1])
    info: dict[str, Any] = {
        "path": path,
        "branch": None,
        "head": None,
        "head_full": None,
        "dirty": None,
        "last_commit_at": None,
        "last_commit_subject": None,
        "recent_commits": [],
        "reachable": False,
    }
    if path:
        branch = _git(path, "branch", "--show-current")
        head = _git(path, "rev-parse", "--short", "HEAD")
        head_full = _git(path, "rev-parse", "HEAD")
        status = _git(path, "status", "--porcelain")
        last = _git(path, "log", "-1", "--format=%ct%x1f%s")
        commits_raw = _git(
            path, "log", "-12", "--format=%h%x1f%ct%x1f%an%x1f%s"
        )
        recent = []
        for line in (commits_raw or "").splitlines():
            parts = line.split("\x1f", 3)
            if len(parts) == 4:
                recent.append(
                    {
                        "sha": parts[0],
                        "timestamp": _ts(parts[1]),
                        "author": parts[2],
                        "subject": parts[3],
                    }
                )
        info.update(
            {
                "branch": branch,
                "head": head,
                "head_full": head_full,
                "dirty": bool(status),
                "reachable": head_full is not None,
                "recent_commits": recent,
            }
        )
        if last:
            last_parts = last.split("\x1f", 1)
            info["last_commit_at"] = _ts(last_parts[0])
            info["last_commit_subject"] = last_parts[1] if len(last_parts) > 1 else None
    _GIT_CACHE[name] = (time.time() + 10, dict(info))
    return info


def _path_exists_relative(repo_path: str | None, rel: str) -> bool:
    if not repo_path or not rel or rel.startswith(("/", "\\")) or ".." in Path(rel).parts:
        return False
    try:
        candidate = (Path(repo_path) / rel).resolve(strict=False)
        root = Path(repo_path).resolve(strict=False)
        return is_within(candidate, root) and candidate.is_file()
    except OSError:
        return False


# ------------------------------------------------------------------------ reports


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
    if not is_within(path, _runs_dir()) or not path.is_file():
        raise FileNotFoundError(f"missing report file: {name}")
    return path


def _per_repo_file(run_id: str, name: str) -> Path:
    if not REPO_NAME_RE.match(name or ""):
        raise ValueError(f"invalid repository name: {name!r}")
    path = _safe_run_dir(run_id) / f"{name}.md"
    if not is_within(path, _runs_dir()) or not path.is_file():
        raise FileNotFoundError(f"missing repository report: {name}")
    return path


def _parse_repo_report(text: str) -> dict:
    details: dict[str, Any] = {
        "branch": None,
        "head": None,
        "commits": None,
        "packages": None,
        "files": None,
        "lenses": [],
        "partial": False,
        "findings": 0,
        "tests": None,
    }
    branch = re.search(r"Branch `([^`]*)`, HEAD `([^`]*)`", text)
    if branch:
        details["branch"] = branch.group(1) or None
        details["head"] = branch.group(2) or None
    coverage = re.search(
        r"Commits in window:\s*(\d+)\.\s*Packages reviewed:\s*(\d+),\s*files:\s*(\d+)\.",
        text,
    )
    if coverage:
        details["commits"] = int(coverage.group(1))
        details["packages"] = int(coverage.group(2))
        details["files"] = int(coverage.group(3))
    lenses = re.search(r"Lenses: ([^\.]+)\.", text)
    if lenses:
        details["lenses"] = [part.strip() for part in lenses.group(1).split(",") if part.strip()]
    details["partial"] = "partial coverage" in text.lower() or "review partial" in text.lower()
    details["findings"] = len(re.findall(r"^## CHK-[0-9A-F]{12}\b", text, re.MULTILINE))
    tests = re.search(r"Tests:\s*(\d+) passed,\s*(\d+) failed,\s*(\d+) not run", text)
    if tests:
        details["tests"] = {
            "passed": int(tests.group(1)),
            "failed": int(tests.group(2)),
            "not_run": int(tests.group(3)),
        }
    return details


def _report_metrics(run_id: str | None) -> dict:
    empty = {
        "available": False,
        "reason": "run has no report directory",
        "summary": None,
        "repos": {},
        "partial_repos": [],
        "files": [],
    }
    if not run_id or not RUN_ID_RE.match(run_id):
        return empty
    try:
        directory = _safe_run_dir(run_id)
    except ValueError as exc:
        return {**empty, "reason": str(exc)}
    if not directory.is_dir():
        return empty
    summary_path = directory / "summary.json"
    if not is_within(summary_path, _runs_dir()) or not summary_path.is_file():
        return {**empty, "reason": "summary.json is missing"}
    try:
        data = json.loads(summary_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return {**empty, "reason": f"summary.json unreadable: {type(exc).__name__}"}
    if not isinstance(data, dict):
        return {**empty, "reason": "summary.json is not an object"}
    summary = data.get("summary") if isinstance(data.get("summary"), dict) else {}
    repos_raw = data.get("repos") if isinstance(data.get("repos"), dict) else {}
    repos: dict[str, dict] = {}
    partial_repos: list[str] = []
    for name, body in repos_raw.items():
        if not isinstance(name, str) or not isinstance(body, str):
            continue
        parsed = _parse_repo_report(body)
        repos[name] = parsed
        if parsed.get("partial"):
            partial_repos.append(name)
    incomplete = summary.get("incomplete", []) if isinstance(summary.get("incomplete"), list) else []
    for line in incomplete:
        text = str(line)
        match = re.match(r"^([A-Za-z0-9][A-Za-z0-9_.-]*):", text)
        if match and match.group(1) not in partial_repos and "partial" in text.lower():
            partial_repos.append(match.group(1))
    files = sorted(
        path.name
        for path in directory.iterdir()
        if path.is_file() and (path.name in ("SUMMARY.md", "summary.json") or path.name.endswith(".md"))
    )
    return {
        "available": True,
        "reason": None,
        "summary": summary,
        "repos": repos,
        "partial_repos": sorted(set(partial_repos)),
        "files": files,
        "incomplete": [str(item) for item in incomplete],
        "elapsed_s": summary.get("elapsed_s"),
    }


def _report_index(max_runs: int = 200) -> list[dict]:
    rows = _query(
        "SELECT * FROM runs ORDER BY started_at DESC LIMIT %s", (max_runs,)
    )
    index = []
    for row in rows:
        run = _run_view(row)
        metrics = _report_metrics(str(row.get("id", "")))
        index.append({"run": run, "metrics": metrics})
    return index


def _latest_review_by_repo(index: list[dict] | None = None) -> dict[str, dict]:
    latest: dict[str, dict] = {}
    for entry in index if index is not None else _report_index():
        metrics = entry["metrics"]
        for repo, coverage in metrics.get("repos", {}).items():
            item = latest.setdefault(
                repo,
                {
                    "run": entry["run"],
                    "coverage": coverage,
                    "partial": repo in metrics.get("partial_repos", []),
                    "metrics": metrics,
                    "successful_run": None,
                },
            )
            if entry["run"].get("status") == "completed" and item["successful_run"] is None:
                item["successful_run"] = entry["run"]
    return latest


# -------------------------------------------------------------------- scheduler/lock


def _scheduled_state() -> dict:
    if os.name != "nt":
        return {"supported": False, "reason": "Windows Task Scheduler only"}
    try:
        result = subprocess.run(
            ["schtasks", "/query", "/TN", TASK_NAME, "/FO", "CSV", "/V"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        if result.returncode != 0:
            return {
                "supported": True,
                "registered": False,
                "task": TASK_NAME,
                "detail": (result.stderr or result.stdout).strip()[:300],
            }
        reader = csv.DictReader(result.stdout.splitlines())
        row = next(reader, None) or {}
        last_result = row.get("Last Result", "")
        last_result_ok = None
        if last_result not in (None, ""):
            try:
                last_result_ok = int(str(last_result).strip()) == 0
            except ValueError:
                last_result_ok = False
        state = str(row.get("Scheduled Task State", ""))
        task_to_run = row.get("Task To Run") or None
        if task_to_run:
            task_to_run = task_to_run.rstrip('"')
        return {
            "supported": True,
            "registered": True,
            "task": TASK_NAME,
            "task_path": row.get("TaskName", f"\\{TASK_NAME}"),
            "enabled": state.strip().lower() == "enabled",
            "state": state or None,
            "status": row.get("Status") or None,
            "next_run": row.get("Next Run Time") or None,
            "last_run": row.get("Last Run Time") or None,
            "last_result": last_result or None,
            "last_result_ok": last_result_ok,
            "logon_mode": row.get("Logon Mode") or None,
            "run_as": row.get("Run As User") or None,
            "task_to_run": task_to_run,
            "start_in": row.get("Start In") or None,
        }
    except Exception as exc:  # noqa: BLE001 - visibility is best-effort
        return {
            "supported": True,
            "registered": None,
            "task": TASK_NAME,
            "detail": f"unreadable: {type(exc).__name__}: {exc}"[:200],
        }


def _check_lock() -> dict | None:
    path = _runs_dir() / ".lock"
    try:
        text = path.read_text(encoding="utf-8").strip()
        age = max(0.0, time.time() - path.stat().st_mtime)
    except OSError:
        return None
    try:
        pid = int(text.split()[0])
    except (ValueError, IndexError):
        return {"held": True, "pid": None, "alive": None, "age_s": round(age, 1)}
    alive = False
    try:
        import psutil

        if psutil.pid_exists(pid):
            try:
                parts = psutil.Process(pid).cmdline()
            except Exception:  # noqa: BLE001 - process detail may be unavailable
                parts = []
            looks_like_check = False
            for index, part in enumerate(parts):
                name = part.replace("/", "\\").rsplit("\\", 1)[-1].lower()
                if name in ("check", "check.exe"):
                    looks_like_check = True
                    break
                if part.lower().endswith("check.cli"):
                    looks_like_check = True
                    break
                if part.lower() == "-m" and index + 1 < len(parts) and parts[index + 1].lower() == "check.cli":
                    looks_like_check = True
                    break
                if part.lower().endswith("\\check\\src\\check\\cli.py"):
                    looks_like_check = True
                    break
            # A recycled PID must not resurrect a stale lock. Only treat the
            # holder as live when process details are unavailable or the
            # command line looks like Check; otherwise the next run clears it.
            alive = (not parts) or looks_like_check
    except Exception:  # noqa: BLE001
        try:
            os.kill(pid, 0)
            alive = True
        except OSError:
            alive = False
    if not alive:
        return None
    return {"held": True, "pid": pid, "alive": True, "age_s": round(age, 1)}


def _stale_lock() -> dict | None:
    path = _runs_dir() / ".lock"
    if not path.exists():
        return None
    if _check_lock() is not None:
        return None
    try:
        age = max(0.0, time.time() - path.stat().st_mtime)
    except OSError:
        age = None
    return {"path": str(path), "age_s": round(age, 1) if age is not None else None}


def _progress_for(run_id: str | None) -> dict:
    if not run_id or not RUN_ID_RE.match(run_id):
        return {"available": False}
    path = _safe_run_dir(run_id) / "progress.json"
    if not path.is_file():
        return {"available": False, "note": "Check has not written repository checkpoints yet."}
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"available": False, "note": "progress.json is unreadable."}
    if not isinstance(raw, dict):
        return {"available": False}
    done = sorted(name for name, state in raw.items() if state == "done")
    return {
        "available": True,
        "checkpoints_done": len(raw),
        "repos_done": done,
        "note": "Check records per-repository completion, not a progress percentage.",
    }


# ------------------------------------------------------------------------ attention


def _attention_items(*, schedule: dict | None = None, latest: dict | None = None) -> list[dict]:
    items: list[dict] = []
    schedule = schedule if schedule is not None else _scheduled_state()
    try:
        cfg = _read_config()
        repair = _section(cfg, "repair")
        max_attempts = int(repair.get("max_attempts", 2) or 2)
        critical = _query(
            "SELECT id, repo, title, severity, status, confidence, design_question, attempts, path "
            "FROM findings "
            "WHERE status IN ('OPEN','BLOCKED') AND severity IN ('CRITICAL','HIGH') "
            "ORDER BY CASE severity WHEN 'CRITICAL' THEN 0 ELSE 1 END, last_seen DESC LIMIT 3"
        )
        for finding in critical:
            fid = str(finding["id"])
            actions = _finding_actions(finding, cfg)
            actions = [action for action in actions if action["id"] != "view_previous_attempts"] + [
                {"id": "view_previous_attempts", "label": "View previous attempts", "primary": False,
                 "available": int(finding.get("attempts") or 0) > 0,
                 "reason": None if int(finding.get("attempts") or 0) > 0 else "no repair attempts recorded"},
            ]
            items.append(
                {
                    "severity": "critical" if finding["severity"] == "CRITICAL" else "warning",
                    "kind": "high_severity_open",
                    "finding_id": fid,
                    "repo": finding["repo"],
                    "title": str(finding.get("title") or ""),
                    "text": f"{finding['severity']} {str(finding['status']).lower()} finding {fid} in {finding['repo']}: {str(finding.get('title') or '')}"[:240],
                    "tab": "findings",
                    "filter": {"repo": finding["repo"], "severity": finding["severity"], "finding": fid},
                    "actions": actions,
                }
            )
        pending = _query(
            "SELECT count(*) AS n FROM findings WHERE status='PENDING_APPLICATION'"
        )
        if pending and int(pending[0].get("n") or 0):
            items.append(
                {
                    "severity": "warning",
                    "kind": "pending_repairs",
                    "text": f"{int(pending[0]['n'])} independently verified repair(s) await application.",
                    "tab": "repairs",
                    "filter": {"state": "pending"},
                }
            )
        if latest is None:
            latest_rows = _query(
                "SELECT id, status, started_at, finished_at FROM runs ORDER BY started_at DESC LIMIT 1"
            )
            latest = latest_rows[0] if latest_rows else None
        if latest:
            status = str(latest.get("status", ""))
            if status not in ("completed", "running"):
                items.append(
                    {
                        "severity": "critical",
                        "kind": "latest_run_failed",
                        "text": f"Latest Check execution {latest['id']} ended {status}.",
                        "tab": "history",
                        "filter": {"status": status},
                    }
                )
            if status == "running" and _check_lock() is None:
                items.append(
                    {
                        "severity": "warning",
                        "kind": "run_without_lock",
                        "text": f"Run {latest['id']} is marked running but holds no single-run lock.",
                        "tab": "history",
                        "filter": {"status": "running"},
                    }
                )
        stale = _stale_lock()
        if stale:
            items.append(
                {
                    "severity": "info",
                    "kind": "stale_lock",
                    "text": "A stale Check lock file is present; the next Check run will treat it as dead and continue.",
                    "tab": "settings",
                    "filter": {},
                }
            )
        if latest:
            metrics = _report_metrics(str(latest.get("id", "")))
            if metrics.get("available") and metrics.get("partial_repos"):
                repos = metrics["partial_repos"]
                items.append(
                    {
                        "severity": "info",
                        "kind": "partial_coverage",
                        "text": f"Latest execution recorded partial review coverage for {len(repos)} repository(ies): {', '.join(repos[:4])}{'…' if len(repos) > 4 else ''}.",
                        "tab": "repositories",
                        "filter": {"review_status": "partial"},
                    }
                )
            budget_lines = [
                line for line in metrics.get("incomplete", [])
                if "budget" in line.lower() or "deadline" in line.lower() or "timed out" in line.lower()
            ]
            if budget_lines:
                items.append(
                    {
                        "severity": "warning",
                        "kind": "execution_limit",
                        "text": f"Latest execution hit an execution limit ({len(budget_lines)} recorded event(s)); coverage is partial.",
                        "tab": "history",
                        "filter": {},
                    }
                )
        if schedule.get("registered") and schedule.get("last_result_ok") is False:
            items.append(
                {
                    "severity": "critical",
                    "kind": "scheduler_failure",
                    "text": f"Windows Task Scheduler last result for '{TASK_NAME}' was {schedule.get('last_result')}.",
                    "tab": "settings",
                    "filter": {},
                }
            )
        cfg = _read_config()
        ai = _section(cfg, "ai")
        apply_to = _section(cfg, "repair").get("apply_to", [])
        if isinstance(apply_to, list) and "check" in {str(item).lower() for item in apply_to}:
            items.append(
                {
                    "severity": "critical",
                    "kind": "self_application_authority",
                    "text": "Check's repair.apply_to includes 'check'. Remove this self-application authority before any run.",
                    "tab": "settings",
                    "filter": {},
                }
            )
        if not str(ai.get("backend", "")).strip():
            items.append(
                {
                    "severity": "warning",
                    "kind": "ai_route_missing",
                    "text": "Check has no AI execution backend configured.",
                    "tab": "settings",
                    "filter": {},
                }
            )
    except Exception as exc:  # noqa: BLE001 - attention is additive, not fatal
        logger.warning("check attention query failed: %s", _safe_error(exc))
    return items


# ------------------------------------------------------------------ finding/repair views


def _repair_state(row: dict) -> str:
    status = str(row.get("status", ""))
    if status == "FIXED_VERIFIED":
        return "applied"
    if status == "PENDING_APPLICATION":
        return "pending"
    if status == "FIXED_UNVERIFIED":
        return "unverified"
    if status == "BLOCKED":
        return "blocked"
    if int(row.get("attempts") or 0) > 0:
        return "failed"
    return "none"


def _finding_view(row: dict, cfg: dict | None = None) -> dict:
    data = dict(row)
    state = _repair_state(data)
    data["repair_state"] = state
    data["repair_verified"] = state in ("pending", "applied")
    data["repair_applied"] = state == "applied"
    data["is_design_question"] = _bool(data.get("design_question"))
    data["is_high_confidence"] = str(data.get("confidence", "")).lower() == "high"
    data["is_low_confidence"] = str(data.get("confidence", "")).lower() == "low"
    data["status_history_available"] = False
    if cfg is not None:
        data["actions"] = _finding_actions(data, cfg)
    return data


def _finding_actions(row: dict, cfg: dict | None = None) -> list[dict]:
    """One authoritative action list for attention rows and finding screens."""
    cfg = cfg if cfg is not None else _read_config()
    status = str(row.get("status") or "")
    repo = str(row.get("repo") or "")
    repo_path = _repo_path(repo)
    reachable = bool(repo_path and Path(repo_path).is_dir())
    attempts = int(row.get("attempts") or 0)
    max_attempts = int(_section(cfg, "repair").get("max_attempts", 2) or 2)
    apply_to = _section(cfg, "repair").get("apply_to", [])
    authorised = isinstance(apply_to, list) and repo in {str(item) for item in apply_to}
    pending = status == "PENDING_APPLICATION" and bool(row.get("repair_commit"))
    fix_reason = None
    fix_available = True
    if not reachable:
        fix_available = False
        fix_reason = "repository path is unavailable"
    elif attempts >= max_attempts:
        fix_available = False
        fix_reason = f"repair attempt budget exhausted ({attempts}/{max_attempts})"
    elif status not in ("OPEN", "BLOCKED"):
        fix_available = False
        fix_reason = f"finding is {status}; a repair workflow is only available for open or blocked findings"
    prompt_reason = None if row.get("id") else "finding id is unavailable"
    apply_reason = None
    apply_available = pending
    if not pending:
        apply_reason = "no independently verified candidate is awaiting application"
    elif not authorised:
        apply_available = False
        apply_reason = f"{repo} is not listed in repair.apply_to; application authority is out of band"
    elif not reachable:
        apply_available = False
        apply_reason = "repository path is unavailable"
    return [
        {"id": "fix", "label": "Fix with Check", "primary": True,
         "available": fix_available, "reason": fix_reason},
        {"id": "prompt", "label": "Generate AI repair prompt", "primary": True,
         "available": bool(row.get("id")), "reason": prompt_reason},
        {"id": "inspect", "label": "Inspect finding", "primary": False,
         "available": True, "reason": None},
        {"id": "recheck", "label": "Recheck finding", "primary": False,
         "available": reachable, "reason": None if reachable else "repository path is unavailable"},
        {"id": "apply", "label": "Apply verified candidate", "primary": False,
         "available": apply_available, "reason": apply_reason},
        {"id": "view_previous_attempts", "label": "View previous attempts", "primary": False,
         "available": bool(row.get("repair_commit")) or attempts > 0,
         "reason": None if (row.get("repair_commit") or attempts > 0) else "no repair attempts recorded"},
        {"id": "defer", "label": "Defer", "primary": False, "available": True, "reason": None},
        {"id": "dismiss", "label": "Dismiss", "primary": False, "available": True, "reason": None},
    ]


def _repair_view(row: dict) -> dict:
    data = _finding_view(row)
    state = data["repair_state"]
    data.update(
        {
            "state": state,
            "verified": state in ("pending", "applied"),
            "applied": state == "applied",
            # The repair branch is discovered from the candidate commit in the
            # repository; finding.run_id may point to an earlier observation.
            "candidate_branch": None,
            "baseline_revision": data.get("rev"),
            "repair_revision": data.get("repair_commit"),
            "summary": (data.get("repair_note") or "")[:1000],
            "verification": (data.get("verify_note") or "")[:1000],
        }
    )
    return data


def _workflow_for(finding_id: str) -> dict | None:
    """Read Check's own workflow evidence file, if one exists."""
    if not FINDING_ID_RE.match(finding_id or ""):
        return None
    path = _runs_dir() / "finding-workflows" / f"{finding_id}.json"
    try:
        if not is_within(path, _runs_dir()) or not path.is_file():
            return None
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def _job_log_tail(finding_id: str, max_chars: int = 8000) -> dict:
    if not FINDING_ID_RE.match(finding_id or ""):
        return {"available": False, "reason": "invalid finding id"}
    try:
        candidates = sorted(
            _runs_dir().glob(f"mc-finding-{finding_id}-*.log"),
            key=lambda item: item.stat().st_mtime,
            reverse=True,
        )
    except OSError:
        candidates = []
    if not candidates:
        return {"available": False, "reason": "no dispatch log recorded"}
    path = candidates[0]
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        return {"available": False, "reason": f"log unreadable: {type(exc).__name__}"}
    return {
        "available": True,
        "path": str(path),
        "tail": text[-max_chars:],
        "truncated": len(text) > max_chars,
    }


def _workflow_facts(workflow: dict | None) -> dict:
    """Find root cause and verifier risks across preserved workflow history."""
    root_cause = ""
    remaining_risks = ""
    node = workflow
    for _ in range(6):
        if not isinstance(node, dict):
            break
        result = node.get("result") if isinstance(node.get("result"), dict) else {}
        evidence = result.get("evidence") if isinstance(result.get("evidence"), dict) else {}
        if not root_cause:
            root_cause = str(evidence.get("root_cause") or "").strip()
        verification = evidence.get("verification")
        if not remaining_risks and isinstance(verification, dict):
            remaining_risks = str(verification.get("residual_risks") or "").strip()
        node = node.get("previous")
    return {"root_cause": root_cause, "remaining_risks": remaining_risks}


def _solution_view(row: dict, cfg: dict) -> dict:
    state = _repair_state(row)
    commit = row.get("repair_commit")
    git = _repair_git_evidence(row) if commit and str(commit) not in ("no-changes", "commit-failed") else {
        "available": False,
        "reason": "no candidate commit recorded",
        "changed_files": [],
        "diff": "",
        "blockers": [],
        "candidate_branch": None,
        "target_head": None,
        "target_branch": None,
        "target_dirty": None,
    }
    apply_to = _section(cfg, "repair").get("apply_to", [])
    authorised = isinstance(apply_to, list) and str(row.get("repo")) in {str(item) for item in apply_to}
    status = str(row.get("status") or "")
    blockers = list(git.get("blockers") or [])
    if status == "PENDING_APPLICATION" and not authorised:
        blockers.append(
            f"{row.get('repo')} is not listed in repair.apply_to; application authority is out of band."
        )
    if status == "PENDING_APPLICATION" and not commit:
        blockers.append("No candidate commit is recorded, so there is nothing to apply.")
    if status in ("OPEN", "BLOCKED"):
        next_action = "Fix with Check, or generate a complete repair prompt for an independent coding agent."
    elif status == "PENDING_APPLICATION":
        next_action = (
            "Inspect the patch and verification evidence, then explicitly approve this exact candidate."
            if authorised else
            "Inspect the patch and verification evidence. Application requires out-of-band repair.apply_to authority."
        )
    elif status == "FIXED_VERIFIED":
        next_action = "Recheck the finding against the current revision to confirm it remains resolved."
    elif status in ("DEFERRED", "DISMISSED"):
        next_action = "No immediate action; the disposition and reason are retained for audit."
    elif status == "STALE":
        next_action = "No current action; the old observation is retained for audit."
    else:
        next_action = "Inspect the evidence and choose an available resolution action."
    workflow = _workflow_for(str(row.get("id") or ""))
    facts = _workflow_facts(workflow)
    root_cause = facts["root_cause"]
    remaining_risks = facts["remaining_risks"]
    attempted = bool(commit or int(row.get("attempts") or 0) > 0 or workflow)
    return {
        "attempted": attempted,
        "repair_state": state,
        "status": status,
        "root_cause": root_cause or (
            "No confirmed root cause recorded." if not attempted else
            "No separate root-cause field recorded by Check; inspect the repair summary and patch."
        ),
        "proposed_solution": (row.get("repair_note") or "").strip() or
                             ("No repair has been attempted." if not attempted else
                              "No proposed solution is recorded."),
        "repair_commit": commit,
        "candidate_branch": git.get("candidate_branch"),
        "files_changed": git.get("changed_files") or [],
        "diff": git.get("diff") or "",
        "git_available": bool(git.get("available")),
        "git_reason": git.get("reason"),
        "tests": "No per-repair test output is persisted by Check's ledger.",
        "verification": (row.get("verify_note") or "").strip() or "No independent verification note recorded.",
        "cost": {
            "raw": "unknown",
            "usd": None,
            "measured": False,
            "note": "Check records execution cost, not a reliable per-finding repair cost.",
        },
        "application": {
            "supported": True,
            "status": "not_applicable" if status != "PENDING_APPLICATION" else (
                "ready" if authorised and not blockers else "blocked"),
            "reason": (
                "No candidate is pending application. Applying any candidate still requires explicit "
                "approval of that exact verified commit."
                if status != "PENDING_APPLICATION" else (
                    "This candidate is verified and eligible for explicit approval of this exact commit."
                    if authorised and not blockers else
                    " ".join(blockers) or "Application gates are not satisfied."
                )
            ),
            "authorised_repository": authorised,
            "blockers": blockers,
            "endpoint": f"/api/check/findings/{row.get('id')}/apply",
            "requirements": [
                "Explicit approval of this exact verified candidate.",
                "Finding remains PENDING_APPLICATION with an independent verifier PASS.",
                "Candidate commit is present on a local check/ branch.",
                "Target revision still equals the candidate baseline and the tree is clean.",
                "Repository is listed in repair.apply_to (authority is never granted by Mission Control).",
            ],
        },
        "remaining_risks": remaining_risks or "Not recorded separately by Check.",
        "next_action": next_action,
        "workflow": workflow,
    }


def _fix_plan(row: dict, cfg: dict) -> dict:
    ai = _section(cfg, "ai")
    budgets = _section(cfg, "budgets")
    repair = _section(cfg, "repair")
    return {
        "model": ai.get("model") or "not configured",
        "verify_model": ai.get("verify_model") or ai.get("model") or "not configured",
        "budgets": {
            "max_repair_calls": budgets.get("max_repair_calls", 0),
            "max_verify_calls": budgets.get("max_verify_calls", 0),
            "max_calls_per_repo": budgets.get("max_calls_per_repo", 0),
            "max_spend_usd": budgets.get("max_spend_usd", 0),
            "reserve_verify": budgets.get("reserve_verify", True),
            "max_attempts": repair.get("max_attempts", 2),
        },
        "scope": {
            "repository": row.get("repo"),
            "repository_path": _repo_path(str(row.get("repo") or "")),
            "affected_file": row.get("path"),
            "finding_id": row.get("id"),
            "expands_to_repository_wide_repair": False,
        },
        "phases": ["retrieve", "investigate", "repair", "test", "verify", "candidate"],
        "application_approval_separate": True,
        "note": "Authorising this workflow authorises investigation and preparation of a verified candidate. It is not approval of an unseen patch.",
    }


def _repair_candidate_clause() -> str:
    return (
        "(status <> 'STALE' AND (repair_commit IS NOT NULL OR attempts > 0 OR status IN "
        "('FIXED_UNVERIFIED','PENDING_APPLICATION','FIXED_VERIFIED','BLOCKED')))"
    )


def _repair_counts() -> dict:
    try:
        rows = _query(f"SELECT status, attempts FROM findings WHERE {_repair_candidate_clause()}")
    except Exception as exc:  # noqa: BLE001
        logger.warning("check repair counts failed: %s", _safe_error(exc))
        return {
            "verified": None,
            "applied": None,
            "pending": None,
            "unverified": None,
            "failed": None,
            "blocked": None,
            "available": False,
        }
    counts = {
        "verified": 0,
        "applied": 0,
        "pending": 0,
        "unverified": 0,
        "failed": 0,
        "blocked": 0,
        "available": True,
    }
    for row in rows:
        state = _repair_state(row)
        if state == "none":
            continue
        counts[state] = counts.get(state, 0) + 1
        if state in ("pending", "applied"):
            counts["verified"] += 1
    return counts


def _findings_counts() -> dict:
    counts = {
        "total": 0,
        "open": 0,
        "blocked": 0,
        "pending": 0,
        "applied": 0,
        "stale": 0,
        "high_confidence_open": 0,
        "design_questions": 0,
        "low_confidence_open": 0,
        "by_status": {},
        "by_severity": {},
        "available": True,
    }
    try:
        for row in _query(
            "SELECT status, severity, confidence, design_question, count(*) AS n "
            "FROM findings GROUP BY status, severity, confidence, design_question"
        ):
            n = int(row.get("n") or 0)
            status = str(row.get("status", ""))
            severity = str(row.get("severity", ""))
            counts["total"] += n
            counts["by_status"][status] = counts["by_status"].get(status, 0) + n
            counts["by_severity"][severity] = counts["by_severity"].get(severity, 0) + n
            if status == "OPEN":
                counts["open"] += n
                if _bool(row.get("design_question")):
                    counts["design_questions"] += n
                else:
                    if str(row.get("confidence", "")).lower() == "high":
                        counts["high_confidence_open"] += n
                    if str(row.get("confidence", "")).lower() == "low":
                        counts["low_confidence_open"] += n
            if status == "BLOCKED":
                counts["blocked"] += n
            if status == "PENDING_APPLICATION":
                counts["pending"] += n
            if status == "FIXED_VERIFIED":
                counts["applied"] += n
            if status == "STALE":
                counts["stale"] += n
    except Exception as exc:  # noqa: BLE001
        logger.warning("check finding counts failed: %s", _safe_error(exc))
        counts["available"] = False
    return counts


# ----------------------------------------------------------------------- API models


class RunDispatch(BaseModel):
    repos: list[str] = Field(default_factory=list)
    review_only: bool = False
    hours: int | None = Field(default=None, ge=1, le=720)
    allow_apply: bool = False


class ConfigUpdate(BaseModel):
    values: dict[str, Any] = Field(default_factory=dict)


# -------------------------------------------------------------------------- status


@router.get("/status")
def status() -> dict:
    """Availability, active run, latest ledger row, schedule and configuration."""
    try:
        rows = _query(
            "SELECT * FROM runs ORDER BY started_at DESC LIMIT 1"
        )
    except Exception as exc:  # noqa: BLE001
        payload = _unavailable("Check database is unreachable; showing no invented state.", exc)
        payload.update(
            {
                "active_run": None,
                "latest_run": None,
                "configuration": _configuration_summary(_read_config()),
                "schedule": _scheduled_state(),
                "attention": [],
                "dispatch_pending": False,
            }
        )
        return payload
    latest = _run_view(rows[0] if rows else None)
    lock = _check_lock()
    cfg = _read_config()
    schedule_state = _scheduled_state()
    run_id = None
    if latest and str(latest.get("status")) == "running":
        run_id = str(latest.get("id"))
    dispatch_pending = time.time() < _DISPATCH_RESERVED_UNTIL
    if dispatch_pending and lock:
        dispatch_pending = False
    if dispatch_pending and latest and _DISPATCH_SUBMITTED_AT:
        latest_started = _ts(latest.get("started_at"))
        if latest_started is not None and latest_started >= _DISPATCH_SUBMITTED_AT - 2:
            dispatch_pending = False
    return {
        "available": True,
        "detail": "Connected to the Check PostgreSQL ledger (read-only).",
        "error": None,
        "active_run": lock,
        "dispatch_pending": dispatch_pending,
        "stale_lock": _stale_lock(),
        "latest_run": latest,
        "progress": _progress_for(run_id) if run_id else {"available": False},
        "configuration": _configuration_summary(cfg),
        "schedule": schedule_state,
        "attention": _attention_items(schedule=schedule_state, latest=latest),
    }


def _configuration_summary(cfg: dict) -> dict:
    ai = _section(cfg, "ai")
    window = _section(cfg, "window")
    budgets = _section(cfg, "budgets")
    repair = _section(cfg, "repair")
    scan = _section(cfg, "scan")
    return {
        "hours": window.get("hours", 48),
        "mode": _mode(cfg),
        "repair_auto": bool(repair.get("auto", False)),
        "apply_to": repair.get("apply_to", []) if isinstance(repair.get("apply_to", []), list) else [],
        "model": ai.get("model", ""),
        "backend": ai.get("backend", ""),
        "configured_repositories": len(_configured_repos(cfg)),
        "budgets": {
            "max_calls": ai.get("max_calls", 0),
            "max_review_calls": budgets.get("max_review_calls", 0),
            "max_repair_calls": budgets.get("max_repair_calls", 0),
            "max_verify_calls": budgets.get("max_verify_calls", 0),
            "max_calls_per_repo": budgets.get("max_calls_per_repo", 0),
            "max_spend_usd": budgets.get("max_spend_usd", 0),
        },
        "scan_roots": scan.get("roots", []),
        "config_path": str(_config_path()),
    }


# ------------------------------------------------------------------------ overview


@router.get("/overview")
def overview() -> dict:
    """Outcome measures for the latest execution plus current ledger totals."""
    try:
        latest_rows = _query("SELECT * FROM runs ORDER BY started_at DESC LIMIT 1")
        finished_rows = _query(
            "SELECT * FROM runs WHERE finished_at IS NOT NULL ORDER BY started_at DESC LIMIT 1"
        )
        cost_rows = _query("SELECT started_at, ai_cost_usd FROM runs")
        findings = _query(
            "SELECT * FROM findings WHERE status <> 'STALE' ORDER BY "
            "CASE status WHEN 'BLOCKED' THEN 0 WHEN 'OPEN' THEN 1 "
            "WHEN 'PENDING_APPLICATION' THEN 2 ELSE 3 END, last_seen DESC LIMIT 6"
        )
        repairs = _query(
            f"SELECT * FROM findings WHERE {_repair_candidate_clause()} "
            "ORDER BY CASE status WHEN 'PENDING_APPLICATION' THEN 0 "
            "WHEN 'FIXED_VERIFIED' THEN 1 WHEN 'BLOCKED' THEN 2 ELSE 3 END, "
            "last_seen DESC LIMIT 6"
        )
    except Exception as exc:  # noqa: BLE001
        return _unavailable("Check database is unreachable; no overview state is invented.", exc)

    cfg = _read_config()
    latest = _run_view(latest_rows[0] if latest_rows else None)
    latest_finished = _run_view(finished_rows[0] if finished_rows else None)
    schedule_state = _scheduled_state()
    execution = latest_finished or latest
    metrics = _report_metrics(str(execution.get("id"))) if execution else _report_metrics(None)
    counts = _findings_counts()
    repairs_counts = _repair_counts()
    total_measured = 0.0
    total_unknown = 0
    today_measured = 0.0
    today_unknown = 0
    today_start = time.mktime(datetime.now().astimezone().replace(
        hour=0, minute=0, second=0, microsecond=0
    ).timetuple())
    for row in cost_rows:
        info = _cost_info(row.get("ai_cost_usd"))
        if info["measured"]:
            total_measured += float(info["usd"] or 0)
        else:
            total_unknown += 1
        started = _ts(row.get("started_at"))
        if started is not None and started >= today_start:
            if info["measured"]:
                today_measured += float(info["usd"] or 0)
            else:
                today_unknown += 1
    latest_info = _cost_info(execution.get("ai_cost_usd")) if execution else None
    summary = metrics.get("summary") or {}
    totals = {
        "repositories_discovered": _summary_number(summary, "repos_discovered", execution.get("repos_discovered") if execution else None),
        "repositories_with_changes": summary.get("repos_with_changes"),
        "repositories_reviewed": _summary_number(summary, "repos_reviewed", execution.get("repos_reviewed") if execution else None),
        "repositories_partial": len(metrics.get("partial_repos", [])),
        "commits_reviewed": summary.get("commits_reviewed"),
        "files_reviewed": summary.get("files_reviewed"),
        "findings_discovered": _summary_number(summary, "findings", execution.get("findings") if execution else None),
        "tests_passed": _summary_number(summary, "tests_passed", execution.get("tests_passed") if execution else None),
        "tests_failed": _summary_number(summary, "tests_failed", execution.get("tests_failed") if execution else None),
        "tests_not_run": _summary_number(summary, "tests_notrun", execution.get("tests_notrun") if execution else None),
        "ai_calls": _summary_number(summary, "ai_calls", execution.get("ai_calls") if execution else None),
        "duration_s": summary.get("elapsed_s") if summary.get("elapsed_s") is not None else (execution.get("duration_s") if execution else None),
        "confirmed_defects": counts.get("high_confidence_open", 0),
        "design_questions": counts.get("design_questions", 0),
        "unresolved": counts.get("open", 0) + counts.get("blocked", 0),
        "verified_repairs": repairs_counts.get("verified"),
        "pending_applications": repairs_counts.get("pending"),
        "applied_repairs": repairs_counts.get("applied"),
        "blocked_repairs": repairs_counts.get("blocked"),
        "failed_repairs": repairs_counts.get("failed"),
    }
    return {
        "available": True,
        "detail": "Latest completed Check execution and live ledger totals.",
        "latest_run": latest,
        "latest_finished_run": latest_finished,
        "latest_run_is_active": bool(latest and latest_finished and latest.get("id") != latest_finished.get("id")),
        "report": {
            "available": metrics.get("available"),
            "reason": metrics.get("reason"),
            "partial_repos": metrics.get("partial_repos", []),
            "incomplete": metrics.get("incomplete", []),
            "files": metrics.get("files", []),
        },
        "counts": counts,
        "repairs": repairs_counts,
        "totals": totals,
        "cost": {
            "latest": latest_info,
            "today": {
                "measured_usd": round(today_measured, 4),
                "unknown_runs": today_unknown,
            },
            "total": {
                "measured_usd": round(total_measured, 4),
                "unknown_runs": total_unknown,
                "runs": len(cost_rows),
            },
            "note": "Measured values come from Check's own run records. Unknown costs are excluded, never zero-filled.",
        },
        "recent_findings": [_finding_view(row, cfg) for row in findings],
        "recent_repairs": [_repair_view(row) for row in repairs],
        "attention": _attention_items(schedule=schedule_state, latest=latest),
        "schedule": schedule_state,
    }


# -------------------------------------------------------------------- repositories


def _review_status(review: dict | None, enabled: bool, open_findings: int) -> str:
    if not enabled:
        return "disabled"
    if review and (review.get("partial") or review.get("run", {}).get("status") != "completed"):
        return "partial"
    if review:
        return "reviewed"
    return "not_reviewed"


def _repo_item(name: str, cfg: dict, aggregate: dict, reviews: dict, *, force_git: bool = False) -> dict:
    scan = _section(cfg, "scan")
    include = [str(item) for item in scan.get("include", []) if isinstance(item, str)]
    excluded = {str(item) for item in scan.get("exclude", []) if isinstance(item, str)}
    inactive = {str(item) for item in scan.get("inactive", []) if isinstance(item, str)}
    enabled = name not in excluded and name not in inactive and (not include or name in include)
    git = _git_info(name, force=force_git)
    review = reviews.get(name)
    agg = aggregate.get(name, {})
    open_n = int(agg.get("open_n") or 0)
    return {
        "name": name,
        "path": git.get("path"),
        "branch": git.get("branch"),
        "head": git.get("head"),
        "head_full": git.get("head_full"),
        "dirty": git.get("dirty"),
        "reachable": git.get("reachable", False),
        "enabled": enabled,
        "configured": name in include if include else enabled,
        "included": name in include if include else enabled,
        "mode": _mode(cfg, name),
        "priority": None,
        "priority_note": "Check has no repository priority field; no priority is invented.",
        "last_review": review.get("run", {}).get("started_at") if review else None,
        "last_review_run": review.get("run", {}).get("id") if review else None,
        "last_review_status": review.get("run", {}).get("status") if review else None,
        "last_successful_review": (
            review.get("successful_run", {}).get("started_at") if review else None
        ),
        "review_status": _review_status(review, enabled, open_n),
        "coverage": review.get("coverage") if review else None,
        "recent_activity": {
            "last_commit_at": git.get("last_commit_at"),
            "last_commit_subject": git.get("last_commit_subject"),
        },
        "open_findings": open_n,
        "pending_repairs": int(agg.get("pending_n") or 0),
        "applied_repairs": int(agg.get("applied_n") or 0),
        "failed_repairs": int(agg.get("failed_n") or 0),
        "blocked_repairs": int(agg.get("blocked_n") or 0),
        "last_seen": agg.get("last_seen"),
        "latest_execution_cost": None,
        "latest_execution_cost_note": "Check records cost per execution, not per repository.",
        "operational_status": "reachable" if git.get("reachable") else "unreachable",
    }


def _repo_aggregate() -> dict:
    try:
        rows = _query(
            "SELECT repo, "
            "count(*) FILTER (WHERE status='OPEN') AS open_n, "
            "count(*) FILTER (WHERE status='PENDING_APPLICATION') AS pending_n, "
            "count(*) FILTER (WHERE status='FIXED_VERIFIED') AS applied_n, "
            "count(*) FILTER (WHERE status='BLOCKED') AS blocked_n, "
            "count(*) FILTER (WHERE status='OPEN' AND attempts > 0) AS failed_n, "
            "max(last_seen) AS last_seen "
            "FROM findings GROUP BY repo"
        )
        return {str(row["repo"]): row for row in rows if row.get("repo")}
    except Exception as exc:  # noqa: BLE001
        logger.warning("check repository aggregate failed: %s", _safe_error(exc))
        return {}


@router.get("/repositories")
def repositories(
    q: str = Query(default=""),
    mode: str = Query(default=""),
    review_status: str = Query(default=""),
    has_unresolved: bool | None = Query(default=None),
    enabled: bool | None = Query(default=None),
    include_disabled: bool = Query(default=False),
    sort: str = Query(default="name"),
    direction: str = Query(default="asc"),
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
) -> dict:
    """Repositories Check can see; excluded entries are opt-in to keep reads light."""
    cfg = _read_config()
    if not cfg:
        return {
            **_unavailable("Check configuration is unreadable."),
            "items": [],
            "total": 0,
            "note": "Repository paths and modes come from Check's TOML configuration.",
        }
    discovered = _repo_paths()
    configured = _configured_repos(cfg)
    all_names = sorted(set(discovered) | set(configured))
    scan = _section(cfg, "scan")
    include = [str(item) for item in scan.get("include", []) if isinstance(item, str)]
    excluded = {str(item) for item in scan.get("exclude", []) if isinstance(item, str)}
    inactive = {str(item) for item in scan.get("inactive", []) if isinstance(item, str)}

    def repo_enabled(name: str) -> bool:
        return name not in excluded and name not in inactive and (not include or name in include)

    if not include_disabled:
        all_names = [name for name in all_names if repo_enabled(name)]
    aggregate = _repo_aggregate()
    reviews = _latest_review_by_repo()
    items = [_repo_item(name, cfg, aggregate, reviews) for name in all_names]
    if q:
        query = q.lower()
        items = [item for item in items if query in item["name"].lower()]
    if mode:
        items = [item for item in items if item["mode"] == mode]
    if review_status:
        items = [item for item in items if item["review_status"] == review_status]
    if has_unresolved is not None:
        items = [item for item in items if (item["open_findings"] > 0) == has_unresolved]
    if enabled is not None:
        items = [item for item in items if item["enabled"] == enabled]
    sort_key = sort if sort in {
        "name", "open_findings", "pending_repairs", "applied_repairs",
        "last_review", "review_status", "mode",
    } else "name"
    reverse = direction.lower() == "desc"

    def key(item: dict):
        value = item.get(sort_key)
        if value is None:
            value = "" if sort_key in ("name", "review_status", "mode", "last_review") else -1
        return value

    items.sort(key=key, reverse=reverse)
    total = len(items)
    return {
        "available": True,
        "items": items[offset:offset + limit],
        "total": total,
        "limit": limit,
        "offset": offset,
        "include_disabled": include_disabled,
        "note": "Priority is not a Check field. Per-repository cost is not recorded by Check. Excluded repositories are hidden by default.",
    }


@router.get("/repositories/{name}")
def repository_detail(name: str) -> dict:
    if not REPO_NAME_RE.match(name or ""):
        raise HTTPException(status_code=422, detail="invalid repository name")
    cfg = _read_config()
    discovered = _repo_paths()
    if name not in discovered and name not in _configured_repos(cfg):
        # A finding may retain a repository that has since been removed from
        # configuration. That is still a real ledger record and worth showing.
        try:
            exists = _query("SELECT 1 FROM findings WHERE repo=%s LIMIT 1", (name,))
        except Exception as exc:  # noqa: BLE001
            return _unavailable("Check database is unreachable.", exc)
        if not exists:
            raise HTTPException(status_code=404, detail="repository is not known to Check")
    aggregate = _repo_aggregate()
    reviews = _latest_review_by_repo()
    item = _repo_item(name, cfg, aggregate, reviews, force_git=True)
    try:
        findings = _query(
            "SELECT * FROM findings WHERE repo=%s AND status <> 'STALE' "
            "ORDER BY last_seen DESC LIMIT 100",
            (name,),
        )
        repairs = _query(
            f"SELECT * FROM findings WHERE repo=%s AND {_repair_candidate_clause()} "
            "ORDER BY last_seen DESC LIMIT 100",
            (name,),
        )
        finding_runs = _query(
            "SELECT DISTINCT run_id FROM findings WHERE repo=%s AND run_id IS NOT NULL "
            "ORDER BY run_id DESC LIMIT 50",
            (name,),
        )
    except Exception as exc:  # noqa: BLE001
        return _unavailable("Check database is unreachable.", exc)
    index = _report_index(max_runs=100)
    history = []
    seen_runs = set()
    for entry in index:
        metrics = entry["metrics"]
        if name in metrics.get("repos", {}) or name in metrics.get("partial_repos", []):
            run = entry["run"]
            history.append(
                {
                    "run": run,
                    "coverage": metrics["repos"].get(name),
                    "partial": name in metrics.get("partial_repos", []),
                }
            )
            seen_runs.add(run.get("id"))
    for row in finding_runs:
        run_id = row.get("run_id")
        if not run_id or run_id in seen_runs:
            continue
        run_rows = _query("SELECT * FROM runs WHERE id=%s", (run_id,))
        if run_rows:
            history.append({"run": _run_view(run_rows[0]), "coverage": None, "partial": False})
    history.sort(key=lambda entry: entry["run"].get("started_at") or 0, reverse=True)
    report_links = [
        {"run_id": entry["run"]["id"], "report": f"/api/check/reports/{entry['run']['id']}"}
        for entry in history[:10]
    ]
    lock = _check_lock()
    blockers = []
    if not item["enabled"]:
        blockers.append("Repository is excluded or not included in Check's configured set.")
    if not item["reachable"]:
        blockers.append("Repository path is missing or not a readable Git working tree.")
    if lock:
        blockers.append(f"A Check run is already active (pid {lock.get('pid')}).")
    return {
        "available": True,
        "repository": item,
        "recent_commits": _git_info(name).get("recent_commits", []),
        "findings": [_finding_view(row, cfg) for row in findings],
        "repairs": [_repair_view(row) for row in repairs],
        "outstanding": [
            _finding_view(row, cfg) for row in findings if row.get("status") in ("OPEN", "BLOCKED")
        ],
        "execution_history": history[:20],
        "reports": report_links,
        "configuration": {
            "enabled": item["enabled"],
            "included": item["included"],
            "mode": item["mode"],
            "priority": None,
            "review_window_hours": _section(cfg, "window").get("hours"),
            "apply_to": _section(cfg, "repair").get("apply_to", []),
            "note": "Repository configuration is owned by Check; this view does not duplicate it.",
        },
        "actions": {
            "can_run": not blockers,
            "blockers": blockers,
            "run_endpoint": "/api/check/runs",
            "run_repos": [name],
        },
        "limitations": [
            "Check stores findings and repair notes, not a full status-transition history.",
            "Check records AI cost per execution, not per repository.",
            "Check has no repository priority field.",
            "Applying a verified repair is not exposed by Check's current CLI; this view never merges branches.",
        ],
    }


# ------------------------------------------------------------------------ findings


@router.get("/findings")
def findings(
    repo: str = Query(default=""),
    severity: str = Query(default=""),
    status: str = Query(default=""),
    confidence: str = Query(default=""),
    finding_type: str = Query(default=""),
    repair: str = Query(default=""),
    q: str = Query(default=""),
    date_field: str = Query(default="last_seen"),
    date_from: str = Query(default=""),
    date_to: str = Query(default=""),
    sort: str = Query(default="last_seen"),
    direction: str = Query(default="desc"),
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
) -> dict:
    if repo and not REPO_NAME_RE.match(repo):
        raise HTTPException(status_code=422, detail="invalid repository name")
    if severity and severity.upper() not in SEVERITIES:
        raise HTTPException(status_code=422, detail="invalid severity")
    if status and status.upper() not in FINDING_STATUSES:
        raise HTTPException(status_code=422, detail="invalid finding status")
    if confidence and confidence.lower() not in CONFIDENCES:
        raise HTTPException(status_code=422, detail="invalid confidence")
    clauses: list[str] = []
    args: list[Any] = []
    if repo:
        clauses.append("repo=%s")
        args.append(repo)
    if severity:
        clauses.append("severity=%s")
        args.append(severity.upper())
    if status:
        clauses.append("status=%s")
        args.append(status.upper())
    else:
        # Stale findings are retained for audit but are not current problems.
        clauses.append("status <> 'STALE'")
    if confidence:
        clauses.append("confidence=%s")
        args.append(confidence.lower())
    if finding_type == "defect":
        clauses.append("COALESCE(design_question,0)=0")
    elif finding_type == "design_question":
        clauses.append("COALESCE(design_question,0)<>0")
    elif finding_type == "high_confidence":
        clauses.append("confidence='high' AND COALESCE(design_question,0)=0")
    elif finding_type == "low_confidence":
        clauses.append("confidence='low'")
    elif finding_type:
        raise HTTPException(status_code=422, detail="invalid finding type")
    if repair == "available":
        clauses.append("(repair_commit IS NOT NULL OR attempts > 0)")
    elif repair == "pending":
        clauses.append("status='PENDING_APPLICATION'")
    elif repair == "applied":
        clauses.append("status='FIXED_VERIFIED'")
    elif repair == "failed":
        clauses.append("status NOT IN ('PENDING_APPLICATION','FIXED_VERIFIED') AND attempts > 0")
    elif repair == "none":
        clauses.append("repair_commit IS NULL AND COALESCE(attempts,0)=0")
    elif repair:
        raise HTTPException(status_code=422, detail="invalid repair filter")
    if q:
        clauses.append("(title ILIKE %s OR path ILIKE %s OR check_key ILIKE %s OR repo ILIKE %s)")
        args.extend([f"%{q}%"] * 4)
    field = date_field if date_field in ("first_seen", "last_seen") else "last_seen"
    if date_from:
        epoch = _date_epoch(date_from)
        if epoch is None:
            raise HTTPException(status_code=422, detail="invalid date_from")
        clauses.append(f"{field} >= %s")
        args.append(epoch)
    if date_to:
        epoch = _date_epoch(date_to, end_of_day=True)
        if epoch is None:
            raise HTTPException(status_code=422, detail="invalid date_to")
        clauses.append(f"{field} <= %s")
        args.append(epoch)
    where = (" WHERE " + " AND ".join(clauses)) if clauses else ""
    sort_key = sort if sort in {
        "last_seen", "first_seen", "severity", "confidence", "repo", "status", "title"
    } else "last_seen"
    if sort_key == "severity":
        order = (
            "CASE severity WHEN 'CRITICAL' THEN 0 WHEN 'HIGH' THEN 1 "
            "WHEN 'MEDIUM' THEN 2 ELSE 3 END"
        )
    else:
        order = sort_key
    reverse = direction.lower() != "asc"
    cfg = _read_config()
    try:
        total = _query(f"SELECT count(*) AS n FROM findings{where}", tuple(args))
        rows = _query(
            f"SELECT * FROM findings{where} ORDER BY {order} "
            f"{'DESC' if reverse else 'ASC'} NULLS LAST LIMIT %s OFFSET %s",
            tuple(args) + (limit, offset),
        )
    except Exception as exc:  # noqa: BLE001
        return {
            **_unavailable("Check database is unreachable.", exc),
            "items": [],
            "total": 0,
            "limit": limit,
            "offset": offset,
        }
    return {
        "available": True,
        "items": [_finding_view(row, cfg) for row in rows],
        "total": int(total[0]["n"]) if total else 0,
        "limit": limit,
        "offset": offset,
        "statuses": list(FINDING_STATUSES),
        "severities": list(SEVERITIES),
        "note": "Confirmed here means Check recorded a non-design question with high confidence; it is not a human adjudication.",
    }


def _date_epoch(value: str, *, end_of_day: bool = False) -> float | None:
    try:
        parsed = datetime.strptime(value, "%Y-%m-%d").astimezone()
    except (TypeError, ValueError):
        return None
    if end_of_day:
        parsed = parsed.replace(hour=23, minute=59, second=59, microsecond=999999)
    return parsed.timestamp()


@router.get("/findings/{finding_id}")
def finding_detail(finding_id: str) -> dict:
    if not FINDING_ID_RE.match(finding_id or ""):
        raise HTTPException(status_code=422, detail="invalid finding id")
    try:
        rows = _query("SELECT * FROM findings WHERE id=%s", (finding_id,))
    except Exception as exc:  # noqa: BLE001
        return _unavailable("Check database is unreachable.", exc)
    if not rows:
        raise HTTPException(status_code=404, detail="finding not found")
    row = dict(rows[0])
    cfg = _read_config()
    finding = _finding_view(row, cfg)
    run_rows: list[dict] = []
    if row.get("run_id"):
        try:
            run_rows = _query("SELECT * FROM runs WHERE id=%s", (row.get("run_id"),))
        except Exception:  # noqa: BLE001
            run_rows = []
    run = _run_view(run_rows[0]) if run_rows else None
    repo_path = _repo_path(str(row.get("repo", "")))
    git = _git_info(str(row.get("repo", ""))) if repo_path else {}
    metrics = _report_metrics(str(row.get("run_id", "")))
    repo_report = metrics.get("repos", {}).get(str(row.get("repo", "")))
    workflow = _workflow_for(finding_id)
    return {
        "available": True,
        "finding": finding,
        "run": run,
        "repository": {
            "name": row.get("repo"),
            "path": repo_path,
            "branch": git.get("branch"),
            "current_revision": git.get("head_full"),
            "current_revision_short": git.get("head"),
            "dirty": git.get("dirty"),
            "report": f"/api/check/repositories/{row.get('repo')}",
        },
        "repair": _repair_view(row) if _repair_state(row) != "none" else None,
        "evidence": {
            "description": row.get("detail"),
            "reproduction": row.get("reproduction"),
            "source_path": row.get("path"),
            "source_available": _path_exists_relative(repo_path, str(row.get("path", ""))),
            "check_key": row.get("check_key"),
            "revision": row.get("rev"),
            "current_revision": git.get("head_full"),
            "report_coverage": repo_report,
            "expected_behaviour": "Not stored by Check as a separate field.",
            "affected_functions": [],
            "line_reference": "Not stored by Check; the canonical prompt includes a current line-numbered source extract.",
        },
        "report": {
            "run_id": row.get("run_id"),
            "endpoint": f"/api/check/reports/{row.get('run_id')}" if row.get("run_id") else None,
        },
        "history": [],
        "history_note": "Check stores first/last observation only; no status-transition history exists in its ledger.",
        "dispositions": {
            "supported": True,
            "note": "Defer and dismiss are recorded by Check with an explicit reason and retained for audit.",
        },
        "actions": finding["actions"],
        "fix_plan": _fix_plan(row, cfg),
        "solution": _solution_view(row, cfg),
        "workflow": workflow,
        "workflow_endpoint": f"/api/check/findings/{finding_id}/workflow",
        "log": _job_log_tail(finding_id),
        "qualification": _qualification_summary(),
    }


# ------------------------------------------------------------------------- repairs


@router.get("/repairs")
def repairs(
    state: str = Query(default=""),
    repo: str = Query(default=""),
    q: str = Query(default=""),
    sort: str = Query(default="last_seen"),
    direction: str = Query(default="desc"),
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
) -> dict:
    if repo and not REPO_NAME_RE.match(repo):
        raise HTTPException(status_code=422, detail="invalid repository name")
    wanted = {item.strip() for item in state.split(",") if item.strip()} if state else set()
    if wanted and not wanted.issubset(set(REPAIR_STATES)):
        raise HTTPException(status_code=422, detail="invalid repair state")
    clauses = [_repair_candidate_clause()]
    args: list[Any] = []
    if repo:
        clauses.append("repo=%s")
        args.append(repo)
    if q:
        clauses.append(
            "(title ILIKE %s OR repair_note ILIKE %s OR verify_note ILIKE %s OR repo ILIKE %s)"
        )
        args.extend([f"%{q}%"] * 4)
    state_clauses: list[str] = []
    if "all" not in wanted and wanted:
        for item in wanted:
            if item == "pending":
                state_clauses.append("status='PENDING_APPLICATION'")
            elif item == "applied":
                state_clauses.append("status='FIXED_VERIFIED'")
            elif item == "unverified":
                state_clauses.append("status='FIXED_UNVERIFIED'")
            elif item == "blocked":
                state_clauses.append("status='BLOCKED'")
            elif item == "failed":
                state_clauses.append(
                    "status NOT IN ('PENDING_APPLICATION','FIXED_VERIFIED','FIXED_UNVERIFIED','BLOCKED') AND attempts > 0"
                )
            elif item == "verified":
                state_clauses.append("status IN ('PENDING_APPLICATION','FIXED_VERIFIED')")
        clauses.append("(" + " OR ".join(state_clauses) + ")")
    where = " WHERE " + " AND ".join(clauses)
    sort_key = sort if sort in {"last_seen", "first_seen", "severity", "repo", "status"} else "last_seen"
    order = (
        "CASE severity WHEN 'CRITICAL' THEN 0 WHEN 'HIGH' THEN 1 WHEN 'MEDIUM' THEN 2 ELSE 3 END"
        if sort_key == "severity" else sort_key
    )
    try:
        total = _query(f"SELECT count(*) AS n FROM findings{where}", tuple(args))
        rows = _query(
            f"SELECT * FROM findings{where} ORDER BY {order} "
            f"{'ASC' if direction.lower() == 'asc' else 'DESC'} NULLS LAST LIMIT %s OFFSET %s",
            tuple(args) + (limit, offset),
        )
    except Exception as exc:  # noqa: BLE001
        return {
            **_unavailable("Check database is unreachable.", exc),
            "items": [],
            "total": 0,
            "limit": limit,
            "offset": offset,
        }
    return {
        "available": True,
        "items": [_repair_view(row) for row in rows],
        "total": int(total[0]["n"]) if total else 0,
        "limit": limit,
        "offset": offset,
        "states": list(REPAIR_STATES),
        "note": "Pending and applied are distinct. A verified repair is not counted as applied until Check's own application path succeeds.",
        "application": {
            "supported": True,
            "reason": "A verified candidate can be applied only by explicit approval of that exact commit; Check revalidates the candidate, target revision, clean tree and repair.apply_to authority.",
            "endpoint": "/api/check/findings/{finding_id}/apply",
        },
    }


def _repair_git_evidence(row: dict) -> dict:
    name = str(row.get("repo", ""))
    commit = str(row.get("repair_commit") or "")
    path = _repo_path(name)
    evidence: dict[str, Any] = {
        "available": False,
        "reason": None,
        "branch_exists": None,
        "candidate_branch": None,
        "changed_files": [],
        "diff": "",
        "target_head": None,
        "target_branch": None,
        "target_dirty": None,
        "blockers": [],
    }
    if not path:
        evidence["reason"] = "repository path is not available"
        return evidence
    target_branch = _git(path, "branch", "--show-current")
    target_head = _git(path, "rev-parse", "--short", "HEAD")
    target_dirty = bool(_git(path, "status", "--porcelain"))
    evidence.update(
        {
            "target_head": target_head,
            "target_branch": target_branch,
            "target_dirty": target_dirty,
        }
    )
    if not commit or commit in ("no-changes", "commit-failed"):
        evidence["reason"] = "no candidate commit was recorded"
        return evidence
    resolved = _git(path, "rev-parse", "--verify", f"{commit}^{{commit}}")
    if not resolved:
        evidence["reason"] = "candidate commit is not present in the repository"
        return evidence
    branches = _git(path, "branch", "--contains", commit, "--format=%(refname:short)")
    candidate_branch = None
    for branch in (branches or "").splitlines():
        branch = branch.strip()
        if branch.startswith("check/") and branch.endswith(f"/{name}"):
            candidate_branch = branch
            break
    evidence["candidate_branch"] = candidate_branch
    evidence["branch_exists"] = bool(candidate_branch)
    files = _git(path, "show", "--format=", "--name-only", commit)
    evidence["changed_files"] = [line for line in (files or "").splitlines() if line.strip()]
    diff = _git(path, "show", "--format=", "--no-ext-diff", "--no-color", "--unified=3", commit)
    evidence["diff"] = (diff or "")[:120000]
    baseline = str(row.get("rev") or "")
    applied = str(row.get("status", "")) == "FIXED_VERIFIED"
    if not applied and baseline and target_head and not (
        target_head == baseline or target_head.startswith(baseline) or baseline.startswith(target_head)
    ):
        evidence["blockers"].append(
            "Target revision has changed since the repair baseline; Check must revalidate before application."
        )
    if not applied and target_dirty:
        evidence["blockers"].append(
            "Target working tree has uncommitted changes; application would be unsafe."
        )
    if not applied and not evidence["branch_exists"]:
        evidence["blockers"].append("Candidate repair branch is not present locally.")
    evidence["available"] = True
    return evidence


@router.get("/repairs/{repair_id}")
def repair_detail(repair_id: str) -> dict:
    if not FINDING_ID_RE.match(repair_id or ""):
        raise HTTPException(status_code=422, detail="invalid repair id")
    try:
        rows = _query("SELECT * FROM findings WHERE id=%s", (repair_id,))
    except Exception as exc:  # noqa: BLE001
        return _unavailable("Check database is unreachable.", exc)
    if not rows:
        raise HTTPException(status_code=404, detail="repair not found")
    row = dict(rows[0])
    if _repair_state(row) == "none":
        raise HTTPException(status_code=404, detail="finding has no recorded repair attempt")
    git_evidence = _repair_git_evidence(row)
    run_id = str(row.get("run_id") or "")
    branch = git_evidence.get("candidate_branch")
    if isinstance(branch, str) and branch.startswith("check/"):
        branch_run = branch.split("/", 2)[1]
        if RUN_ID_RE.match(branch_run):
            run_id = branch_run
    run = None
    if run_id:
        run_rows = _query("SELECT * FROM runs WHERE id=%s", (run_id,))
        run = _run_view(run_rows[0]) if run_rows else None
    metrics = _report_metrics(run_id)
    cfg = _read_config()
    repair = _repair_view(row)
    repair["candidate_branch"] = git_evidence.get("candidate_branch")
    repair["branch_exists"] = git_evidence.get("branch_exists")
    finding = _finding_view(row, cfg)
    solution = _solution_view(row, cfg)
    return {
        "available": True,
        "repair": repair,
        "finding": finding,
        "run": run,
        "repository": {
            "name": row.get("repo"),
            "path": _repo_path(str(row.get("repo", ""))),
            "report": f"/api/check/repositories/{row.get('repo')}",
        },
        "evidence": {
            "before": {
                "revision": row.get("rev"),
                "description": row.get("detail"),
                "reproduction": row.get("reproduction"),
            },
            "after": {
                "summary": row.get("repair_note"),
                "verification": row.get("verify_note"),
                "commit": row.get("repair_commit"),
            },
            "report": f"/api/check/reports/{run_id}" if run_id else None,
            "report_available": metrics.get("available"),
            "test_output": None,
            "test_output_note": "Check does not persist per-repair test output in its ledger or reports.",
        },
        "git": git_evidence,
        "application": {
            "supported": True,
            "reason": solution["application"]["reason"],
            "status": solution["application"]["status"],
            "blockers": solution["application"]["blockers"],
            "endpoint": f"/api/check/findings/{repair_id}/apply",
            "requirements_if_applied_by_check": solution["application"]["requirements"],
        },
        "actions": finding["actions"],
        "solution": solution,
        "workflow": _workflow_for(repair_id),
        "warning": (
            "Application changes the local target branch only after explicit approval of this exact "
            "verified candidate. Check never pushes or deploys."
        ),
    }


# ------------------------------------------------------------------------- history


@router.get("/history")
def history(
    status: str = Query(default=""),
    repo: str = Query(default=""),
    date_from: str = Query(default=""),
    date_to: str = Query(default=""),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> dict:
    clauses: list[str] = []
    args: list[Any] = []
    if status:
        clauses.append("status=%s")
        args.append(status)
    if date_from:
        epoch = _date_epoch(date_from)
        if epoch is None:
            raise HTTPException(status_code=422, detail="invalid date_from")
        clauses.append("started_at >= %s")
        args.append(epoch)
    if date_to:
        epoch = _date_epoch(date_to, end_of_day=True)
        if epoch is None:
            raise HTTPException(status_code=422, detail="invalid date_to")
        clauses.append("started_at <= %s")
        args.append(epoch)
    if repo:
        if not REPO_NAME_RE.match(repo):
            raise HTTPException(status_code=422, detail="invalid repository name")
        run_ids: set[str] = set()
        try:
            for row in _query(
                "SELECT DISTINCT run_id FROM findings WHERE repo=%s AND run_id IS NOT NULL",
                (repo,),
            ):
                run_ids.add(str(row["run_id"]))
        except Exception as exc:  # noqa: BLE001
            return {
                **_unavailable("Check database is unreachable.", exc),
                "items": [],
                "total": 0,
            }
        for entry in _report_index(max_runs=200):
            if repo in entry["metrics"].get("repos", {}):
                run_ids.add(str(entry["run"].get("id")))
        if not run_ids:
            return {
                "available": True,
                "items": [],
                "total": 0,
                "limit": limit,
                "offset": offset,
                "note": "No execution records contain this repository.",
            }
        clauses.append("id = ANY(%s)")
        args.append(sorted(run_ids))
    where = (" WHERE " + " AND ".join(clauses)) if clauses else ""
    try:
        total = _query(f"SELECT count(*) AS n FROM runs{where}", tuple(args))
        rows = _query(
            f"SELECT * FROM runs{where} ORDER BY started_at DESC LIMIT %s OFFSET %s",
            tuple(args) + (limit, offset),
        )
    except Exception as exc:  # noqa: BLE001
        return {
            **_unavailable("Check database is unreachable.", exc),
            "items": [],
            "total": 0,
            "limit": limit,
            "offset": offset,
        }
    items = []
    for row in rows:
        run = _run_view(row)
        metrics = _report_metrics(str(run.get("id")))
        summary = metrics.get("summary") or {}
        run["report_available"] = metrics.get("available")
        run["report_reason"] = metrics.get("reason")
        run["commits_reviewed"] = summary.get("commits_reviewed")
        run["files_reviewed"] = summary.get("files_reviewed")
        run["repos_with_changes"] = summary.get("repos_with_changes")
        run["partial"] = bool(metrics.get("incomplete"))
        run["partial_repos"] = metrics.get("partial_repos", [])
        run["duration_s"] = run.get("duration_s") or (
            round(float(summary["elapsed_s"]), 1) if summary.get("elapsed_s") is not None else None
        )
        run["trigger"] = None
        items.append(run)
    return {
        "available": True,
        "items": items,
        "total": int(total[0]["n"]) if total else 0,
        "limit": limit,
        "offset": offset,
        "note": "Check's ledger does not record whether a run was scheduled or manual, nor its execution mode; those values are shown as unknown rather than guessed.",
    }


@router.get("/history/analytics")
def history_analytics(days: int = Query(default=30, ge=1, le=365)) -> dict:
    since = time.time() - days * 86400
    try:
        rows = _query(
            "SELECT * FROM runs WHERE started_at >= %s ORDER BY started_at ASC", (since,)
        )
    except Exception as exc:  # noqa: BLE001
        return _unavailable("Check database is unreachable.", exc)
    daily: dict[str, dict] = {}
    for row in rows:
        run = _run_view(row)
        started = _ts(run.get("started_at"))
        if started is None:
            continue
        day = datetime.fromtimestamp(started).astimezone().date().isoformat()
        bucket = daily.setdefault(
            day,
            {
                "date": day,
                "runs": 0,
                "cost_measured_usd": 0.0,
                "cost_unknown_runs": 0,
                "findings": 0,
                "verified_repairs": 0,
                "applied_repairs": 0,
                "outstanding": 0,
                "repos_discovered": 0,
                "repos_reviewed": 0,
                "duration_s": 0.0,
            },
        )
        bucket["runs"] += 1
        info = _cost_info(run.get("ai_cost_usd"))
        if info["measured"]:
            bucket["cost_measured_usd"] += float(info["usd"] or 0)
        else:
            bucket["cost_unknown_runs"] += 1
        bucket["findings"] += int(run.get("findings") or 0)
        bucket["verified_repairs"] += int(run.get("pending") or 0) + int(run.get("fixed_verified") or 0)
        bucket["applied_repairs"] += int(run.get("fixed_verified") or 0)
        bucket["outstanding"] = int(run.get("unresolved") or 0)
        bucket["repos_discovered"] = max(bucket["repos_discovered"], int(run.get("repos_discovered") or 0))
        bucket["repos_reviewed"] = max(bucket["repos_reviewed"], int(run.get("repos_reviewed") or 0))
        bucket["duration_s"] += float(run.get("duration_s") or 0)
    series = []
    for day in sorted(daily):
        bucket = daily[day]
        bucket["cost_measured_usd"] = round(bucket["cost_measured_usd"], 4)
        bucket["duration_s"] = round(bucket["duration_s"], 1)
        discovered = bucket["repos_discovered"]
        bucket["review_coverage_pct"] = (
            round(100.0 * bucket["repos_reviewed"] / discovered, 1) if discovered else None
        )
        series.append(bucket)
    return {
        "available": True,
        "days": days,
        "series": series,
        "sufficient": len(rows) >= 2,
        "note": "Charts use actual runs in the selected period. Missing cost remains unknown. No historical data is fabricated.",
    }


# ------------------------------------------------------------------------- reports


@router.get("/reports/latest")
def report_latest() -> dict:
    try:
        rows = _query("SELECT id FROM runs ORDER BY started_at DESC LIMIT 1")
    except Exception as exc:  # noqa: BLE001
        return _unavailable("Check database is unreachable.", exc)
    if not rows:
        return {"available": True, "detail": "no runs recorded yet", "report": None}
    return report_for(str(rows[0]["id"]))


@router.get("/reports/{run_id}")
def report_for(run_id: str) -> dict:
    try:
        directory = _safe_run_dir(run_id)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    if not directory.is_dir():
        raise HTTPException(status_code=404, detail=f"no report directory for run {run_id}")
    metrics = _report_metrics(run_id)
    return {
        "available": metrics.get("available", directory.is_dir()),
        "run_id": run_id,
        "summary": metrics.get("summary") or {},
        "repos": metrics.get("repos") or {},
        "partial_repos": metrics.get("partial_repos") or [],
        "incomplete": metrics.get("incomplete") or [],
        "files": metrics.get("files") or [],
        "reason": metrics.get("reason"),
    }


@router.get("/reports/{run_id}/file")
def report_file(run_id: str, name: str = Query(...)) -> dict:
    """Read one report artefact inside the run directory; no arbitrary paths."""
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
    return {
        "available": True,
        "run_id": run_id,
        "name": name,
        "content": content[:300000],
        "truncated": len(content) > 300000,
    }


# -------------------------------------------------------------------- configuration


@router.get("/config")
def check_config() -> dict:
    cfg = _read_config()
    if not cfg:
        return {
            "available": False,
            "detail": "Check configuration unreadable.",
            "source": str(_config_path()),
        }
    ai = _section(cfg, "ai")
    window = _section(cfg, "window")
    budgets = _section(cfg, "budgets")
    repair = _section(cfg, "repair")
    scan = _section(cfg, "scan")
    store = _section(cfg, "store")
    run = _section(cfg, "run")
    return {
        "available": True,
        "source": str(_config_path()),
        "mode": _mode(cfg),
        "window": {
            "hours": window.get("hours"),
            "max_package_chars": window.get("max_package_chars"),
        },
        "ai": {
            "backend": ai.get("backend"),
            "model": ai.get("model"),
            "verify_model": ai.get("verify_model"),
            "timeout": ai.get("timeout"),
            "max_calls": ai.get("max_calls"),
            "auto_approve": ai.get("auto_approve"),
            "note": "Provider credentials are held by the AI route and are never returned here.",
        },
        "budgets": {
            "max_review_calls": budgets.get("max_review_calls", 0),
            "max_repair_calls": budgets.get("max_repair_calls", 0),
            "max_verify_calls": budgets.get("max_verify_calls", 0),
            "max_calls_per_repo": budgets.get("max_calls_per_repo", 0),
            "max_spend_usd": budgets.get("max_spend_usd", 0),
            "reserve_verify": budgets.get("reserve_verify", True),
        },
        "repair": {
            "auto": bool(repair.get("auto", False)),
            "apply_to": repair.get("apply_to", []) if isinstance(repair.get("apply_to", []), list) else [],
            "max_attempts": repair.get("max_attempts", 0),
            "push": bool(repair.get("push", False)),
            "note": "repair.apply_to is an explicit application authority. Mission Control shows it read-only and does not grant it.",
        },
        "scan": {
            "roots": scan.get("roots", []),
            "include": scan.get("include", []),
            "exclude": scan.get("exclude", []),
            "exclude_dirs": scan.get("exclude_dirs", []),
            "inactive": scan.get("inactive", []),
            "max_depth": scan.get("max_depth", 0),
        },
        "run": {
            "dir": run.get("dir"),
            "concurrency": run.get("concurrency"),
            "timeout": run.get("timeout"),
        },
        "store": {
            "backend": store.get("backend", "postgres"),
            "dsn_env": store.get("dsn_env", "CHECK_DSN"),
            "note": "Connection strings are never exposed; the environment variable name is configuration, not a credential.",
        },
        "editable": {
            "supported": True,
            "fields": sorted(SAFE_CONFIG_FIELDS),
            "note": "Only bounded execution settings are editable. Repair application authority, model route, discovery scope and storage are read-only.",
        },
        "applies": "next execution",
        "restart_required": False,
    }


def _validate_config_values(values: dict[str, Any]) -> None:
    if not isinstance(values, dict) or not values:
        raise HTTPException(status_code=422, detail="values must be a non-empty object")
    if len(values) > 20:
        raise HTTPException(status_code=422, detail="at most 20 settings may be changed at once")
    for key, value in values.items():
        expected = SAFE_CONFIG_FIELDS.get(key)
        if expected is None:
            raise HTTPException(status_code=422, detail=f"setting is not editable: {key}")
        if expected == "int":
            if isinstance(value, bool) or not isinstance(value, int):
                raise HTTPException(status_code=422, detail=f"{key} must be an integer")
        elif expected == "number":
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise HTTPException(status_code=422, detail=f"{key} must be a number")


def _resolve_check_cmd() -> list[str]:
    explicit = _env("CHECK_CMD")
    if explicit:
        return [explicit]
    found = shutil.which("check")
    if found:
        return [found]
    return [sys.executable, "-m", "check.cli"]


@router.post("/config")
def update_check_config(body: ConfigUpdate, session: Session = Depends(get_session)) -> dict:
    _validate_config_values(body.values)
    argv = _resolve_check_cmd() + [
        "--config", str(_config_path()),
        "config", "set", "--json", json.dumps(body.values, sort_keys=True),
    ]
    try:
        result = subprocess.run(
            argv, capture_output=True, text=True, timeout=45, stdin=subprocess.DEVNULL
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise HTTPException(status_code=409, detail=f"could not run Check config command: {exc}")
    if result.returncode != 0:
        message = (result.stderr or result.stdout).strip()[-1000:]
        raise HTTPException(status_code=422, detail=message or "Check rejected the configuration change")
    try:
        payload = json.loads(result.stdout)
    except ValueError:
        raise HTTPException(status_code=502, detail="Check returned an unreadable configuration confirmation")
    changed = ",".join(sorted(body.values))
    _audit(
        session,
        title="Check configuration updated",
        detail=f"Bounded Check settings updated through check config set: {changed}.",
        metadata={"changed": sorted(body.values), "path": str(_config_path())},
    )
    return {"ok": True, "check": payload, "applies": "next execution"}


# ----------------------------------------------------------------------- cost/qual


@router.get("/costs/summary")
def costs_summary(days: int = Query(default=30, ge=1, le=365)) -> dict:
    since = time.time() - days * 86400
    try:
        rows = _query(
            "SELECT * FROM runs WHERE started_at >= %s ORDER BY started_at ASC", (since,)
        )
    except Exception as exc:  # noqa: BLE001
        return _unavailable("Check database is unreachable.", exc)
    total, measured, unknown = 0.0, 0, 0
    by_day: dict[str, dict] = {}
    findings = 0
    repairs = 0
    for row in rows:
        info = _cost_info(row.get("ai_cost_usd"))
        day = datetime.fromtimestamp(float(row.get("started_at") or 0)).astimezone().date().isoformat()
        bucket = by_day.setdefault(day, {"date": day, "measured_usd": 0.0, "unknown_runs": 0, "runs": 0})
        bucket["runs"] += 1
        if info["measured"]:
            total += float(info["usd"] or 0)
            measured += 1
            bucket["measured_usd"] += float(info["usd"] or 0)
        else:
            unknown += 1
            bucket["unknown_runs"] += 1
        findings += int(row.get("findings") or 0)
        repairs += int(row.get("fixed_verified") or 0) + int(row.get("pending") or 0)
    for bucket in by_day.values():
        bucket["measured_usd"] = round(bucket["measured_usd"], 4)
    return {
        "available": True,
        "days": days,
        "total_measured": round(total, 4),
        "runs_measured": measured,
        "runs_unknown": unknown,
        "runs": len(rows),
        "by_day": [by_day[day] for day in sorted(by_day)],
        "findings_observed": findings,
        "verified_repairs_observed": repairs,
        "cost_per_finding_usd": round(total / findings, 4) if findings and measured else None,
        "cost_per_verified_repair_usd": round(total / repairs, 4) if repairs and measured else None,
        "by_repository": None,
        "by_model": None,
        "attribution_note": "Check records cost per execution only; repository and model attribution are unavailable and are not estimated.",
        "note": "Unknown costs are excluded, never zero-filled.",
    }


def _qualification_summary() -> dict:
    return {
        "precision": {
            "value": 0.83,
            "scope": "frozen corpus, blind review (CHECK-02)",
            "note": "5/6 relevant findings confirmed in the recorded evaluation.",
        },
        "recall_corpus": {
            "value": 0.50,
            "scope": "original frozen corpus (10 defect cases)",
            "note": "The 70% target was missed; this remains an open limitation.",
        },
        "recall_heldout": {
            "value": 0.25,
            "scope": "4 unseen held-out cases",
            "note": "The 70% target was missed; CHECK-04B did not establish a general recall gain.",
        },
        "known_weakness": "silent missing-operation defects",
        "known_limitation": "model nondeterminism",
        "caveat": (
            "A clean Check report does not prove a repository is defect-free. "
            "Precision and recall are historical qualification measurements on a small corpus, "
            "not live defect rates."
        ),
    }


@router.get("/qualifications")
def qualifications() -> dict:
    return {"available": True, **_qualification_summary()}


# ----------------------------------------------------------------------- dispatch


def _validate_dispatch(body: RunDispatch) -> tuple[list[str], dict]:
    repos: list[str] = []
    for name in body.repos:
        if not REPO_NAME_RE.match(name or ""):
            raise HTTPException(status_code=422, detail=f"invalid repository name: {name!r}")
        if name not in repos:
            repos.append(name)
    cfg = _read_config()
    allowed = set(_configured_repos(cfg))
    unknown = [name for name in repos if name not in allowed]
    if unknown:
        raise HTTPException(
            status_code=422,
            detail=f"repositories not in Check's configured set: {unknown}",
        )
    repair = _section(cfg, "repair")
    apply_to = repair.get("apply_to", []) if isinstance(repair.get("apply_to", []), list) else []
    if not body.review_only and apply_to and not body.allow_apply:
        raise HTTPException(
            status_code=422,
            detail=(
                "Check is configured for auto-apply on at least one repository. "
                "Retry with explicit allow_apply=true after reviewing the authorised targets."
            ),
        )
    return repos, cfg


def _spawn_check(argv: list[str], log_prefix: str) -> tuple[int, str, str]:
    log_path = _runs_dir() / f"{log_prefix}-{datetime.now(timezone.utc):%Y%m%d-%H%M%S}.log"
    try:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        log = open(log_path, "w", encoding="utf-8")
    except OSError as exc:
        raise HTTPException(status_code=409, detail=f"cannot write dispatch log: {exc}")
    try:
        proc = subprocess.Popen(
            argv,
            stdout=log,
            stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL,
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
    return proc.pid, str(log_path), str(log_path)


@router.post("/runs")
def dispatch_run(body: RunDispatch, session: Session = Depends(get_session)) -> dict:
    """Start Check's own CLI detached; Check's single-run lock stays authoritative."""
    global _DISPATCH_RESERVED_UNTIL, _DISPATCH_SUBMITTED_AT
    repos, cfg = _validate_dispatch(body)
    if not _DISPATCH_LOCK.acquire(blocking=False):
        raise HTTPException(status_code=409, detail="another Mission Control dispatch is in progress")
    try:
        if time.time() < _DISPATCH_RESERVED_UNTIL:
            raise HTTPException(status_code=409, detail="a Check dispatch was just submitted; wait for its lock")
        lock = _check_lock()
        if lock:
            raise HTTPException(
                status_code=409,
                detail=f"a Check run is already active (pid {lock.get('pid')})",
            )
        argv = _resolve_check_cmd() + ["--config", str(_config_path()), "run"]
        for name in repos:
            argv += ["--repo", name]
        if body.hours:
            argv += ["--hours", str(body.hours)]
        if body.review_only:
            argv += ["--review-only"]
        dispatch_id = uuid.uuid4().hex[:12]
        _DISPATCH_SUBMITTED_AT = time.time()
        pid, log_path, _ = _spawn_check(argv, f"mc-dispatch-{dispatch_id}")
        _DISPATCH_RESERVED_UNTIL = time.time() + 15
        mode = "review-only" if body.review_only else _mode(cfg)
        _audit(
            session,
            title="Check run dispatched",
            detail=(
                f"Mode {mode}; repositories {', '.join(repos) if repos else 'all configured'}; "
                f"review window {body.hours if body.hours is not None else _section(cfg, 'window').get('hours')} hours."
            ),
            source_id=dispatch_id,
            metadata={
                "dispatch_id": dispatch_id,
                "mode": mode,
                "repositories": repos or _configured_repos(cfg),
                "hours": body.hours,
                "review_only": body.review_only,
                "allow_apply": body.allow_apply,
                "pid": pid,
            },
        )
        return {
            "accepted": True,
            "dispatch_id": dispatch_id,
            "pid": pid,
            "log": log_path,
            "mode": mode,
            "repositories": repos or _configured_repos(cfg),
            "hours": body.hours if body.hours is not None else _section(cfg, "window").get("hours"),
            "run_id": None,
            "note": (
                "Check is running independently. Its execution id appears in history when "
                "the runner writes its first ledger checkpoint. Check's own lock prevents duplicates."
            ),
        }
    finally:
        _DISPATCH_LOCK.release()


@router.post("/runs/resume")
def resume_run(session: Session = Depends(get_session)) -> dict:
    global _DISPATCH_RESERVED_UNTIL, _DISPATCH_SUBMITTED_AT
    if not _DISPATCH_LOCK.acquire(blocking=False):
        raise HTTPException(status_code=409, detail="another Mission Control dispatch is in progress")
    try:
        if time.time() < _DISPATCH_RESERVED_UNTIL:
            raise HTTPException(status_code=409, detail="a Check dispatch was just submitted")
        lock = _check_lock()
        if lock:
            raise HTTPException(
                status_code=409,
                detail=f"a Check run is already active (pid {lock.get('pid')})",
            )
        try:
            latest = _query("SELECT id, status FROM runs ORDER BY started_at DESC LIMIT 1")
        except Exception as exc:  # noqa: BLE001
            return _unavailable("Check database is unreachable.", exc)
        if not latest or str(latest[0].get("status")) != "interrupted":
            raise HTTPException(status_code=409, detail="no interrupted latest run to resume")
        argv = _resolve_check_cmd() + ["--config", str(_config_path()), "resume"]
        dispatch_id = uuid.uuid4().hex[:12]
        _DISPATCH_SUBMITTED_AT = time.time()
        pid, log_path, _ = _spawn_check(argv, f"mc-resume-{dispatch_id}")
        _DISPATCH_RESERVED_UNTIL = time.time() + 15
        _audit(
            session,
            title="Check run resumed",
            detail=f"Resumed interrupted Check run {latest[0]['id']}.",
            source_id=dispatch_id,
            metadata={"dispatch_id": dispatch_id, "run_id": latest[0]["id"], "pid": pid},
        )
        return {
            "accepted": True,
            "dispatch_id": dispatch_id,
            "pid": pid,
            "log": log_path,
            "mode": "resume",
            "run_id": latest[0]["id"],
            "note": "Check is resuming its latest interrupted run.",
        }
    finally:
        _DISPATCH_LOCK.release()


# ----------------------------------------------------------------------- schedule


@router.get("/schedule")
def schedule() -> dict:
    return _scheduled_state()


@router.post("/schedule/pause")
def schedule_pause(session: Session = Depends(get_session)) -> dict:
    return _schedule_set(False, session)


@router.post("/schedule/enable")
def schedule_enable(session: Session = Depends(get_session)) -> dict:
    return _schedule_set(True, session)


def _schedule_set(enable: bool, session: Session) -> dict:
    if os.name != "nt":
        raise HTTPException(status_code=409, detail="Windows Task Scheduler only")
    action = "/enable" if enable else "/disable"
    try:
        result = subprocess.run(
            ["schtasks", "/change", "/TN", TASK_NAME, action],
            capture_output=True,
            text=True,
            timeout=60,
        )
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=409, detail=f"scheduler unreachable: {exc}")
    if result.returncode != 0:
        raise HTTPException(
            status_code=409,
            detail=f"scheduler refused: {(result.stderr or result.stdout).strip()[:300]}",
        )
    _audit(
        session,
        title=f"Check schedule {'enabled' if enable else 'paused'}",
        detail=f"Windows Task Scheduler task '{TASK_NAME}' was {'enabled' if enable else 'paused'}.",
        metadata={"task": TASK_NAME, "enabled": enable},
    )
    return {"ok": True, "enabled": enable, "task": TASK_NAME, "schedule": _scheduled_state()}


# ---------------------------------------------------------------------- finding actions

FINDING_ACTIONS = ("recheck", "repair", "defer", "dismiss")
PROMPT_KINDS = ("investigation", "repair", "verification", "comprehensive", "multiple", "repository")


class FindingAction(BaseModel):
    reason: str | None = None
    authorize_apply: bool = False


class FindingFixRequest(BaseModel):
    authorised: bool = False


class FindingApplyRequest(BaseModel):
    commit: str
    confirm: bool = False


def _run_check_json(argv: list[str], timeout: int = 90) -> tuple[bool, dict | None, str | None]:
    """Run `check <argv>` with Check's own config and parse JSON stdout.

    Mission Control never executes Check logic itself; it delegates to
    Check's CLI so Check remains the authoritative engine and holds the
    single-run lock. Returns (ok, parsed_json, error_message).
    """
    ok, text, error = _run_check_text(argv, timeout)
    if not ok:
        return False, None, error
    try:
        return True, json.loads(text), None
    except ValueError:
        return False, None, "check returned unreadable JSON"


def _run_check_text(argv: list[str], timeout: int = 90) -> tuple[bool, str | None, str | None]:
    """Run `check <argv>` and return raw stdout text (copyable Markdown)."""
    cmd = _resolve_check_cmd() + ["--config", str(_config_path())] + argv
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL)
    except FileNotFoundError:
        return False, None, "check CLI is not installed on this host"
    except subprocess.TimeoutExpired as exc:
        return False, None, f"check command timed out: {exc}"
    except OSError as exc:
        return False, None, f"could not run check command: {exc}"
    if result.returncode != 0:
        return False, None, (result.stderr or result.stdout or "check command failed").strip()[:1000]
    return True, result.stdout, None


def _valid_finding_id(finding_id: str) -> bool:
    return bool(FINDING_ID_RE.match(finding_id or ""))


@router.post("/findings/{finding_id}/recheck")
def finding_recheck(finding_id: str, session: Session = Depends(get_session)) -> dict:
    """Re-check one finding at the current repository revision."""
    if not _valid_finding_id(finding_id):
        raise HTTPException(status_code=422, detail="invalid finding id")
    ok, data, error = _run_check_json(["finding", finding_id, "recheck"], timeout=600)
    if not ok:
        raise HTTPException(status_code=409, detail=error or "recheck failed")
    _audit(session, title="Check finding rechecked", detail=f"Re-checked finding {finding_id}",
           source_id=finding_id, metadata={"operation": "recheck", "finding_id": finding_id,
                                           "result_status": (data or {}).get("status")})
    return {
        "accepted": True,
        "operation": "recheck",
        "finding_id": finding_id,
        "result": data,
        "workflow": _workflow_for(finding_id),
        "log": _job_log_tail(finding_id),
    }


@router.post("/findings/{finding_id}/repair")
def finding_repair(finding_id: str, body: FindingAction = FindingAction(),
                   session: Session = Depends(get_session)) -> dict:
    """Attempt an isolated repair of one finding without applying it.

    Application is never accepted here: repairing authorises investigation
    and preparation, not advance approval of an unseen patch.
    """
    if not _valid_finding_id(finding_id):
        raise HTTPException(status_code=422, detail="invalid finding id")
    if body.authorize_apply:
        raise HTTPException(
            status_code=422,
            detail=("repair authorisation does not approve an unseen patch; use the separate "
                    "apply action after inspecting the verified candidate"),
        )
    ok, data, error = _run_check_json(["finding", finding_id, "repair"], timeout=900)
    if not ok:
        raise HTTPException(status_code=409, detail=error or "repair failed")
    _audit(session, title="Check finding repair attempted", detail=f"Repair attempted for {finding_id}",
           source_id=finding_id, metadata={"operation": "repair", "finding_id": finding_id,
                                           "authorize_apply": False})
    return {"accepted": True, "operation": "repair", "finding_id": finding_id, "result": data}


@router.post("/findings/{finding_id}/resolve")
def finding_resolve(finding_id: str, body: FindingFixRequest,
                    session: Session = Depends(get_session)) -> dict:
    """Dispatch the complete finding-scoped workflow up to approval.

    Check performs retrieval, reproduction, isolated repair, tests and
    independent verification. The endpoint returns immediately; progress is
    read from Check's workflow evidence endpoint.
    """
    if not _valid_finding_id(finding_id):
        raise HTTPException(status_code=422, detail="invalid finding id")
    if not body.authorised:
        raise HTTPException(status_code=422, detail="explicit authorisation is required")
    try:
        rows = _query("SELECT * FROM findings WHERE id=%s", (finding_id,))
    except Exception as exc:  # noqa: BLE001
        return _unavailable("Check database is unreachable.", exc)
    if not rows:
        raise HTTPException(status_code=404, detail="finding not found")
    row = dict(rows[0])
    cfg = _read_config()
    actions = {item["id"]: item for item in _finding_actions(row, cfg)}
    if not actions["fix"]["available"]:
        raise HTTPException(status_code=409, detail=actions["fix"]["reason"] or "fix unavailable")
    lock = _check_lock()
    if lock:
        raise HTTPException(
            status_code=409,
            detail=f"a Check run or workflow is already active (pid {lock.get('pid')})",
        )
    dispatch_id = uuid.uuid4().hex[:12]
    argv = _resolve_check_cmd() + [
        "--config", str(_config_path()), "finding", finding_id, "resolve",
    ]
    pid, log_path, _ = _spawn_check(argv, f"mc-finding-{finding_id}-resolve-{dispatch_id}")
    _audit(
        session,
        title="Check finding resolution authorised",
        detail=(f"Authorised Check to retrieve, investigate, repair and independently verify "
                f"{finding_id}. Application remains a separate approval."),
        source_id=finding_id,
        metadata={"operation": "resolve", "finding_id": finding_id, "dispatch_id": dispatch_id,
                  "pid": pid, "model": _section(cfg, "ai").get("model")},
    )
    return {
        "accepted": True,
        "operation": "resolve",
        "finding_id": finding_id,
        "dispatch_id": dispatch_id,
        "pid": pid,
        "log": log_path,
        "workflow_endpoint": f"/api/check/findings/{finding_id}/workflow",
        "fix_plan": _fix_plan(row, cfg),
        "note": ("Check is executing the finding workflow under its own single-run lock. "
                 "It will stop at a verified candidate; it will not apply it."),
    }


@router.post("/findings/{finding_id}/apply")
def finding_apply(finding_id: str, body: FindingApplyRequest,
                  session: Session = Depends(get_session)) -> dict:
    """Apply one explicitly approved, verified candidate.

    This is a separate decision from repair authorisation. Check revalidates
    the candidate identity, target revision, clean tree and repair.apply_to
    authority before a local merge. No push or deployment occurs.
    """
    if not _valid_finding_id(finding_id):
        raise HTTPException(status_code=422, detail="invalid finding id")
    commit = (body.commit or "").strip()
    if not re.match(r"^[0-9a-fA-F]{7,40}$", commit):
        raise HTTPException(status_code=422, detail="invalid candidate commit")
    if not body.confirm:
        raise HTTPException(status_code=422, detail="explicit confirmation is required")
    try:
        rows = _query("SELECT * FROM findings WHERE id=%s", (finding_id,))
    except Exception as exc:  # noqa: BLE001
        return _unavailable("Check database is unreachable.", exc)
    if not rows:
        raise HTTPException(status_code=404, detail="finding not found")
    row = dict(rows[0])
    if str(row.get("status")) != "PENDING_APPLICATION":
        raise HTTPException(status_code=409, detail="finding has no candidate pending application")
    recorded = str(row.get("repair_commit") or "")
    if not recorded or not (recorded.startswith(commit) or commit.startswith(recorded)):
        raise HTTPException(status_code=409, detail="candidate commit does not match the verified candidate")
    if "verifier PASS" not in str(row.get("verify_note") or ""):
        raise HTTPException(status_code=409, detail="candidate has no independent verification PASS")
    lock = _check_lock()
    if lock:
        raise HTTPException(
            status_code=409,
            detail=f"a Check run or workflow is already active (pid {lock.get('pid')})",
        )
    dispatch_id = uuid.uuid4().hex[:12]
    argv = _resolve_check_cmd() + [
        "--config", str(_config_path()), "finding", finding_id, "apply",
        "--confirm", "--commit", commit,
    ]
    pid, log_path, _ = _spawn_check(argv, f"mc-finding-{finding_id}-apply-{dispatch_id}")
    _audit(
        session,
        title="Check verified candidate approved for application",
        detail=f"Explicitly approved candidate {commit} for {finding_id}; local application only.",
        source_id=finding_id,
        metadata={"operation": "apply", "finding_id": finding_id, "commit": commit,
                  "dispatch_id": dispatch_id, "pid": pid},
    )
    return {
        "accepted": True,
        "operation": "apply",
        "finding_id": finding_id,
        "commit": commit,
        "dispatch_id": dispatch_id,
        "pid": pid,
        "log": log_path,
        "workflow_endpoint": f"/api/check/findings/{finding_id}/workflow",
        "note": "Check is revalidating and applying this exact candidate locally; it will recheck afterwards.",
    }


@router.get("/findings/{finding_id}/workflow")
def finding_workflow(finding_id: str) -> dict:
    """Read Check's durable workflow evidence for one finding."""
    if not _valid_finding_id(finding_id):
        raise HTTPException(status_code=422, detail="invalid finding id")
    workflow = _workflow_for(finding_id)
    log = _job_log_tail(finding_id)
    if workflow is None:
        return {
            "available": False,
            "finding_id": finding_id,
            "state": "not_started",
            "reason": "Check has not recorded a workflow for this finding.",
            "log": log,
        }
    return {
        "available": True,
        "finding_id": finding_id,
        "workflow": workflow,
        "state": workflow.get("state"),
        "current_phase": workflow.get("current_phase"),
        "log": log,
    }


@router.post("/findings/{finding_id}/defer")
def finding_defer(finding_id: str, body: FindingAction,
                  session: Session = Depends(get_session)) -> dict:
    """Defer a finding with an auditable explicit reason."""
    if not _valid_finding_id(finding_id):
        raise HTTPException(status_code=422, detail="invalid finding id")
    if not body.reason or not str(body.reason).strip():
        raise HTTPException(status_code=422, detail="reason is required for deferral")
    ok, data, error = _run_check_json(["finding", finding_id, "defer", "--reason", str(body.reason)])
    if not ok:
        raise HTTPException(status_code=409, detail=error or "defer failed")
    _audit(session, title="Check finding deferred", detail=f"Deferred {finding_id}: {body.reason}",
           source_id=finding_id, metadata={"operation": "defer", "finding_id": finding_id,
                                           "reason": body.reason})
    return {"accepted": True, "operation": "defer", "finding_id": finding_id, "result": data}


@router.post("/findings/{finding_id}/dismiss")
def finding_dismiss(finding_id: str, body: FindingAction,
                    session: Session = Depends(get_session)) -> dict:
    """Dismiss a finding with an auditable explicit reason."""
    if not _valid_finding_id(finding_id):
        raise HTTPException(status_code=422, detail="invalid finding id")
    if not body.reason or not str(body.reason).strip():
        raise HTTPException(status_code=422, detail="reason is required for dismissal")
    ok, data, error = _run_check_json(["finding", finding_id, "dismiss", "--reason", str(body.reason)])
    if not ok:
        raise HTTPException(status_code=409, detail=error or "dismiss failed")
    _audit(session, title="Check finding dismissed", detail=f"Dismissed {finding_id}: {body.reason}",
           source_id=finding_id, metadata={"operation": "dismiss", "finding_id": finding_id,
                                           "reason": body.reason})
    return {"accepted": True, "operation": "dismiss", "finding_id": finding_id, "result": data}


@router.get("/findings/{finding_id}/prompts/{kind}")
def finding_prompt(finding_id: str, kind: str) -> dict:
    """Generate a canonical Check prompt for one finding.

    Returns copyable Markdown (for the clipboard) plus the structured JSON
    payload. Mission Control consumes the canonical Check output.
    """
    if not _valid_finding_id(finding_id):
        raise HTTPException(status_code=422, detail="invalid finding id")
    if kind not in PROMPT_KINDS:
        raise HTTPException(status_code=422, detail=f"unknown prompt kind: {kind}")
    ok_md, markdown, error_md = _run_check_text(["prompt", kind, finding_id])
    ok_json, payload, error_json = _run_check_json(["prompt", "--json", kind, finding_id])
    if not ok_md:
        raise HTTPException(status_code=409, detail=error_md or "prompt generation failed")
    return {
        "available": True,
        "kind": kind,
        "finding_id": finding_id,
        "markdown": markdown or "",
        "json_payload": payload or {},
    }


@router.get("/capabilities")
def capabilities() -> dict:
    """Machine-readable description of Check's supported operations."""
    ok, data, error = _run_check_json(["capabilities", "--json"])
    if not ok:
        return {
            "available": False,
            "detail": error or "capabilities unavailable",
            "capabilities": [],
        }
    return {"available": True, "capabilities": data.get("capabilities", [])}

