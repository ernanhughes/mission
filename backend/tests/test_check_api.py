"""Check integration tests: Mission Control views over Check's real ledger.

Check-side data lives in the disposable ``check_test`` database named by
``CHECK_TEST_DSN``. Mission Control itself runs on tmp SQLite through the
standard fixtures. The operational ``CHECK_DSN`` database is never used here.
"""
from __future__ import annotations

import json
import os
import subprocess
import tempfile
import time
import urllib.parse
from pathlib import Path

import pytest

TEST_DSN = os.environ.get("CHECK_TEST_DSN", "")
needs_check_db = pytest.mark.skipif(not TEST_DSN, reason="CHECK_TEST_DSN not set")

_SCHEMA_READY = False


def _pg():
    import psycopg

    return psycopg.connect(TEST_DSN, connect_timeout=10)


def _guard_test_db() -> str:
    dbname = (urllib.parse.urlparse(TEST_DSN).path or "").lstrip("/").lower()
    if "test" not in dbname:
        raise RuntimeError(f"refusing to use non-test database {dbname!r}")
    return dbname


def _wipe():
    _guard_test_db()
    con = _pg()
    try:
        with con.cursor() as cur:
            cur.execute("DELETE FROM findings")
            cur.execute("DELETE FROM runs")
        con.commit()
    finally:
        con.close()


def _ensure_schema(cfg_path=None):
    global _SCHEMA_READY
    if _SCHEMA_READY:
        return
    import shutil as _shutil
    exe = _shutil.which("check")
    if not exe or not TEST_DSN:
        pytest.skip("check CLI or CHECK_TEST_DSN unavailable")
    archive = os.path.join(tempfile.gettempdir(), "check-mc-seed.db")
    if os.path.exists(archive):
        os.remove(archive)
    import sqlite3 as _sqlite3
    con = _sqlite3.connect(archive)
    con.execute("CREATE TABLE runs (id TEXT PRIMARY KEY, started_at REAL, finished_at REAL, "
                "status TEXT, hours INTEGER)")
    con.execute("INSERT INTO runs VALUES ('mc-seed-baseline', 1.0, 2.0, 'completed', 48)")
    con.execute("CREATE TABLE findings (id TEXT PRIMARY KEY, repo TEXT, status TEXT)")
    con.execute("INSERT INTO findings VALUES ('MC-SEED-1', 'mc-test-seed', 'OPEN')")
    con.commit()
    con.close()
    env = dict(os.environ, CHECK_DSN=TEST_DSN)
    args = [exe]
    if cfg_path:
        args += ["--config", str(cfg_path)]
    args += ["migrate", "--sqlite", archive]
    p = subprocess.run(args, capture_output=True, text=True, timeout=180, env=env)
    assert p.returncode == 0, p.stdout[-2000:] + p.stderr[-2000:]
    out = json.loads(p.stdout)
    assert out.get("ok") is True, out
    con = _pg()
    try:
        with con.cursor() as cur:
            cur.execute("DELETE FROM findings WHERE id = 'MC-SEED-1'")
            cur.execute("DELETE FROM runs WHERE id = 'mc-seed-baseline'")
        con.commit()
    finally:
        con.close()
    _SCHEMA_READY = True


def _git(path: Path, *args: str) -> str:
    result = subprocess.run(["git", "-C", str(path), *args], capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stderr
    return result.stdout.strip()


def _make_repo(path: Path, name: str, files: dict[str, str] | None = None) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    _git(path, "init", "-q")
    _git(path, "config", "user.email", "mc-check-test@example.invalid")
    _git(path, "config", "user.name", "MC Check Test")
    payload = files or {"app.py": f"# {name}\nvalue = 1\n"}
    for rel, text in payload.items():
        target = path / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    _git(path, "add", "-A")
    _git(path, "commit", "-q", "-m", f"initial {name}")
    return path


def _write_config(path: Path, run_dir: Path, root: Path, include: list[str],
                  *, apply_to: list[str] | None = None, ai_backend: str = "mock") -> Path:
    apply = json.dumps(apply_to or [])
    path.write_text(
        "[scan]\n"
        f"roots = [{json.dumps(str(root))}]\n"
        f"include = {json.dumps(include)}\n"
        "exclude = []\n"
        "inactive = []\n"
        "max_depth = 2\n"
        "[window]\n"
        "hours = 48\n"
        "max_package_chars = 12000\n"
        "[repair]\n"
        "auto = true\n"
        f"apply_to = {apply}\n"
        "max_attempts = 2\n"
        "push = false\n"
        "[ai]\n"
        f"backend = {json.dumps(ai_backend)}\n"
        "model = 'mock'\n"
        "timeout = 60\n"
        "max_calls = 20\n"
        "auto_approve = false\n"
        "[run]\n"
        f"dir = {json.dumps(str(run_dir))}\n"
        "concurrency = 1\n"
        "timeout = 120\n"
        "[budgets]\n"
        "max_review_calls = 10\n"
        "max_repair_calls = 5\n"
        "max_verify_calls = 5\n"
        "max_calls_per_repo = 10\n"
        "max_spend_usd = 1.0\n"
        "reserve_verify = true\n"
        "[store]\n"
        "backend = 'postgres'\n"
        "dsn_env = 'CHECK_DSN'\n",
        encoding="utf-8",
    )
    return path


@pytest.fixture(autouse=True)
def reset_check_module_state(monkeypatch):
    from mission_control.api import check as check_api

    check_api._REPO_CACHE.clear()
    check_api._GIT_CACHE.clear()
    monkeypatch.setattr(check_api, "_DISPATCH_RESERVED_UNTIL", 0.0)
    monkeypatch.setattr(check_api, "_DISPATCH_SUBMITTED_AT", 0.0)
    yield
    check_api._REPO_CACHE.clear()
    check_api._GIT_CACHE.clear()


@pytest.fixture()
def check_env(tmp_path, monkeypatch):
    root = tmp_path / "projects"
    root.mkdir()
    _make_repo(root / "mc-test-alpha", "mc-test-alpha", {
        "app.py": "# alpha\nvalue = 1\n",
        "docs/readme.md": "# readme\n",
    })
    _make_repo(root / "mc-test-beta", "mc-test-beta", {"app.py": "# beta\nvalue = 2\n"})
    run_dir = tmp_path / "runs"
    run_dir.mkdir()
    cfg = _write_config(tmp_path / "check-test.toml", run_dir, root,
                        ["mc-test-alpha", "mc-test-beta"])
    monkeypatch.setenv("CHECK_DSN", TEST_DSN)
    monkeypatch.setenv("CHECK_RUNS_DIR", str(run_dir))
    monkeypatch.setenv("CHECK_CONFIG", str(cfg))
    monkeypatch.delenv("CHECK_CMD", raising=False)
    _wipe()
    _ensure_schema(cfg)
    yield {"run_dir": run_dir, "cfg": cfg, "root": root}
    _wipe()


def _seed_run(run_id="2026-01-01_000000", status="completed", cost="0.0042 (measured over 9 agent steps)",
              hours=48, repos_discovered=3, repos_reviewed=2, findings=2,
              fixed_verified=1, pending=1, unresolved=1, tests_passed=3, tests_failed=0,
              tests_notrun=0, ai_calls=5, started=None, finished=None):
    now = time.time()
    con = _pg()
    try:
        with con.cursor() as cur:
            cur.execute(
                "INSERT INTO runs (id, started_at, finished_at, status, hours, "
                "repos_discovered, repos_reviewed, findings, fixed_verified, pending, "
                "unresolved, tests_passed, tests_failed, tests_notrun, ai_calls, ai_cost_usd) "
                "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) "
                "ON CONFLICT (id) DO NOTHING",
                (run_id, started if started is not None else now - 100,
                 finished if finished is not None else now - 20, status, hours,
                 repos_discovered, repos_reviewed, findings, fixed_verified, pending,
                 unresolved, tests_passed, tests_failed, tests_notrun, ai_calls, cost),
            )
        con.commit()
    finally:
        con.close()


def _seed_finding(
    fid="CHK-AAAAAAAAAAAA",
    repo="mc-test-alpha",
    status="OPEN",
    severity="HIGH",
    run_id="2026-01-01_000000",
    *,
    confidence="high",
    design_question=0,
    path="app.py",
    attempts=0,
    repair_commit=None,
    repair_note=None,
    verify_note=None,
    title="Scoped review check",
    rev="abc123",
    first_seen=None,
    last_seen=None,
):
    now = time.time()
    con = _pg()
    try:
        with con.cursor() as cur:
            cur.execute(
                "INSERT INTO findings (id, run_id, repo, rev, severity, status, path, "
                "check_key, title, detail, reproduction, first_seen, last_seen, attempts, "
                "confidence, design_question, lens, repair_commit, repair_note, verify_note) "
                "VALUES (%s,%s,%s,%s,%s,%s,%s,'k',%s,'detail text','repro steps',%s,%s,%s,"
                "%s,%s,'integrity',%s,%s,%s) "
                "ON CONFLICT (id) DO UPDATE SET status=EXCLUDED.status, attempts=EXCLUDED.attempts",
                (
                    fid, run_id, repo, rev, severity, status, path, title,
                    first_seen if first_seen is not None else now - 50,
                    last_seen if last_seen is not None else now - 5,
                    attempts, confidence, design_question, repair_commit,
                    repair_note, verify_note,
                ),
            )
        con.commit()
    finally:
        con.close()


def _write_report(run_dir: Path, run_id: str, *, overall: dict | None = None,
                  repos: dict[str, str] | None = None, summary_md: str | None = None):
    directory = run_dir / run_id
    directory.mkdir(parents=True, exist_ok=True)
    payload = {
        "summary": overall or {
            "run_id": run_id,
            "hours": 48,
            "status": "completed",
            "elapsed_s": 80.0,
            "ai_calls": 5,
            "ai_cost_usd": "0.0042 (measured over 9 agent steps)",
            "incomplete": [],
            "repos_discovered": 3,
            "repos_reviewed": 2,
            "repos_with_changes": 2,
            "findings": 2,
            "fixed_verified": 1,
            "pending": 1,
            "unresolved": 1,
            "tests_passed": 3,
            "tests_failed": 0,
            "tests_not_run": 0,
            "commits_reviewed": 7,
            "files_reviewed": 11,
        },
        "repos": repos or {},
        "findings": [],
    }
    (directory / "summary.json").write_text(json.dumps(payload), encoding="utf-8")
    (directory / "SUMMARY.md").write_text(summary_md or f"# CHECK\n\nRun: `{run_id}`\n", encoding="utf-8")
    for name, body in (repos or {}).items():
        (directory / f"{name}.md").write_text(body, encoding="utf-8")
    return directory


def _repo_md(name: str, *, commits=2, packages=3, files=4, partial=False, findings=1) -> str:
    lines = [
        f"# {name}",
        "",
        "Branch `main`, HEAD `abc123`.",
        f"Commits in window: {commits}. Packages reviewed: {packages}, files: {files}. Lenses: integrity.",
        "",
    ]
    if partial:
        lines += [
            "Coverage note: at least one package exceeded the size cap and was reviewed "
            "as an over-long unit — treat as partial coverage.",
            "",
        ]
    for index in range(findings):
        lines += [f"## CHK-{index:012X} [HIGH/high] OPEN", "Path: `app.py` · check: `test`", "Title", ""]
    lines.append("Tests: 1 passed, 0 failed, 0 not run.")
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------------- status


@needs_check_db
def test_status_unavailable_without_dsn(client, monkeypatch):
    monkeypatch.delenv("CHECK_DSN", raising=False)
    response = client.get("/api/check/status")
    assert response.status_code == 200
    body = response.json()
    assert body["available"] is False
    assert body["error"]


@needs_check_db
def test_status_overview_real_ledger_and_report(client, check_env):
    _seed_run()
    _seed_run("2026-01-02_000000", cost="unknown", findings=0, fixed_verified=0,
              pending=0, unresolved=0, started=time.time() - 50, finished=time.time() - 10)
    _seed_finding("CHK-AAAAAAAAAAAA", "mc-test-alpha", "OPEN", "HIGH", attempts=0)
    _seed_finding("CHK-BBBBBBBBBBBB", "mc-test-alpha", "OPEN", "LOW", confidence="low",
                  design_question=1, title="Design question")
    _seed_finding("CHK-CCCCCCCCCCCC", "mc-test-alpha", "FIXED_VERIFIED", "MEDIUM",
                  repair_commit="deadbee", repair_note="fixed", verify_note="verifier PASS")
    _seed_finding("CHK-DDDDDDDDDDDD", "mc-test-beta", "PENDING_APPLICATION", "MEDIUM",
                  repair_commit="c0ffee", repair_note="fixed", verify_note="verifier PASS")
    _seed_finding("CHK-EEEEEEEEEEEE", "mc-test-beta", "BLOCKED", "MEDIUM", attempts=2,
                  repair_note="attempt budget exhausted")
    _seed_finding("CHK-FFFFFFFFFFFF", "mc-test-alpha", "OPEN", "MEDIUM", attempts=1,
                  confidence="medium", repair_note="tests failed",
                  verify_note="not verified: tests did not pass")
    _write_report(check_env["run_dir"], "2026-01-02_000000",
                  overall={
                      "run_id": "2026-01-02_000000", "status": "completed",
                      "elapsed_s": 120.0, "ai_calls": 0, "ai_cost_usd": "unknown",
                      "incomplete": ["mc-test-alpha: review partial: budget exhausted"],
                      "repos_discovered": 3, "repos_reviewed": 1,
                      "repos_with_changes": 1, "findings": 0, "fixed_verified": 0,
                      "pending": 0, "unresolved": 0, "tests_passed": 0,
                      "tests_failed": 0, "tests_not_run": 0, "commits_reviewed": 4,
                      "files_reviewed": 6,
                  },
                  repos={"mc-test-alpha": _repo_md("mc-test-alpha", partial=True, findings=0)})

    status = client.get("/api/check/status").json()
    assert status["available"] is True
    assert status["latest_run"]["id"] == "2026-01-02_000000"
    assert status["schedule"]["task"] == "Check daily engineering review"
    assert status["configuration"]["mode"] == "repair-pending"
    assert status["active_run"] is None

    overview = client.get("/api/check/overview").json()
    assert overview["available"] is True
    assert overview["latest_finished_run"]["id"] == "2026-01-02_000000"
    assert overview["counts"]["open"] == 3
    assert overview["counts"]["high_confidence_open"] == 1
    assert overview["counts"]["design_questions"] == 1
    assert overview["repairs"]["applied"] == 1
    assert overview["repairs"]["pending"] == 1
    assert overview["repairs"]["blocked"] == 1
    assert overview["repairs"]["failed"] == 1
    assert overview["repairs"]["verified"] == 2
    assert overview["totals"]["repositories_reviewed"] == 1
    assert overview["totals"]["commits_reviewed"] == 4
    assert overview["totals"]["files_reviewed"] == 6
    assert overview["totals"]["repositories_partial"] == 1
    assert overview["cost"]["total"]["measured_usd"] == 0.0042
    assert overview["cost"]["total"]["unknown_runs"] == 1
    assert overview["cost"]["latest"]["measured"] is False
    assert overview["cost"]["latest"]["usd"] is None
    assert any(item["kind"] == "pending_repairs" for item in overview["attention"])
    assert any(item["kind"] == "high_severity_open" for item in overview["attention"])
    assert any(item["kind"] == "partial_coverage" for item in overview["attention"])


@needs_check_db
def test_unknown_cost_never_zero_filled(client, check_env):
    _seed_run(cost="unknown", started=time.time() - 30, finished=time.time() - 10)
    overview = client.get("/api/check/overview").json()
    assert overview["cost"]["latest"]["usd"] is None
    assert overview["cost"]["latest"]["measured"] is False
    assert overview["cost"]["total"]["measured_usd"] == 0.0
    assert overview["cost"]["total"]["unknown_runs"] == 1
    summary = client.get("/api/check/costs/summary", params={"days": 365}).json()
    assert summary["available"] is True
    assert summary["total_measured"] == 0.0
    assert summary["runs_unknown"] == 1
    assert summary["cost_per_finding_usd"] is None


# ------------------------------------------------------------------- repositories


@needs_check_db
def test_repositories_filters_and_detail(client, check_env):
    _seed_run()
    _seed_finding("CHK-AAAAAAAAAAAA", "mc-test-alpha", "OPEN", "HIGH")
    _seed_finding("CHK-BBBBBBBBBBBB", "mc-test-beta", "PENDING_APPLICATION", "MEDIUM",
                  repair_commit="abc", repair_note="fixed", verify_note="PASS")
    _write_report(check_env["run_dir"], "2026-01-01_000000",
                  repos={"mc-test-alpha": _repo_md("mc-test-alpha", commits=3, packages=4, files=5)})

    listing = client.get("/api/check/repositories").json()
    assert listing["available"] is True
    assert listing["total"] == 2
    by_name = {item["name"]: item for item in listing["items"]}
    alpha = by_name["mc-test-alpha"]
    assert alpha["open_findings"] == 1
    assert alpha["review_status"] == "reviewed"
    assert alpha["last_successful_review"] is not None
    assert alpha["coverage"]["files"] == 5
    assert alpha["mode"] == "repair-pending"
    assert alpha["priority"] is None
    assert by_name["mc-test-beta"]["review_status"] == "not_reviewed"

    unresolved = client.get("/api/check/repositories", params={"has_unresolved": "true"}).json()
    assert {item["name"] for item in unresolved["items"]} == {"mc-test-alpha"}
    pending = client.get("/api/check/repositories", params={"q": "beta"}).json()
    assert [item["name"] for item in pending["items"]] == ["mc-test-beta"]
    reviewed = client.get("/api/check/repositories", params={"review_status": "reviewed"}).json()
    assert [item["name"] for item in reviewed["items"]] == ["mc-test-alpha"]

    detail = client.get("/api/check/repositories/mc-test-alpha").json()
    assert detail["available"] is True
    assert detail["repository"]["path"].endswith("mc-test-alpha")
    assert detail["recent_commits"]
    assert detail["actions"]["can_run"] is True
    assert detail["findings"][0]["id"] == "CHK-AAAAAAAAAAAA"
    assert detail["limitations"]
    assert client.get("/api/check/repositories/bad%20name").status_code == 422
    assert client.get("/api/check/repositories/not-a-repo").status_code == 404


# ----------------------------------------------------------------------- findings


@needs_check_db
def test_findings_filters_sort_and_detail(client, check_env):
    _seed_run()
    now = time.time()
    _seed_finding("CHK-AAAAAAAAAAAA", "mc-test-alpha", "OPEN", "HIGH",
                  title="Alpha high", path="app.py", last_seen=now - 10)
    _seed_finding("CHK-BBBBBBBBBBBB", "mc-test-beta", "OPEN", "LOW",
                  title="Beta low", confidence="low", design_question=1,
                  path="app.py", last_seen=now - 20)
    _seed_finding("CHK-CCCCCCCCCCCC", "mc-test-alpha", "PENDING_APPLICATION", "MEDIUM",
                  title="Pending repair", repair_commit="abc", repair_note="fixed",
                  verify_note="PASS", last_seen=now - 5)

    all_items = client.get("/api/check/findings").json()
    assert all_items["total"] == 3
    assert all_items["items"][0]["id"] == "CHK-CCCCCCCCCCCC"

    high = client.get("/api/check/findings", params={"severity": "HIGH"}).json()
    assert high["total"] == 1 and high["items"][0]["id"] == "CHK-AAAAAAAAAAAA"
    design = client.get("/api/check/findings", params={"finding_type": "design_question"}).json()
    assert design["total"] == 1 and design["items"][0]["id"] == "CHK-BBBBBBBBBBBB"
    high_conf = client.get("/api/check/findings", params={"finding_type": "high_confidence"}).json()
    assert high_conf["total"] == 2
    assert "CHK-AAAAAAAAAAAA" in {item["id"] for item in high_conf["items"]}
    pending = client.get("/api/check/findings", params={"repair": "pending"}).json()
    assert pending["total"] == 1 and pending["items"][0]["id"] == "CHK-CCCCCCCCCCCC"
    search = client.get("/api/check/findings", params={"q": "Beta"}).json()
    assert search["total"] == 1 and search["items"][0]["id"] == "CHK-BBBBBBBBBBBB"
    ascending = client.get("/api/check/findings", params={"sort": "last_seen", "direction": "asc"}).json()
    assert ascending["items"][0]["id"] == "CHK-BBBBBBBBBBBB"

    detail = client.get("/api/check/findings/CHK-AAAAAAAAAAAA").json()
    assert detail["available"] is True
    assert detail["evidence"]["description"] == "detail text"
    assert detail["evidence"]["reproduction"] == "repro steps"
    assert detail["evidence"]["source_available"] is True
    assert detail["history"] == []
    assert detail["dispositions"]["supported"] is True
    assert detail["qualification"]["caveat"]
    action_ids = {item["id"] for item in detail["actions"]}
    assert {"fix", "prompt", "recheck", "apply"} <= action_ids
    assert detail["solution"]["attempted"] is False
    assert detail["solution"]["next_action"]
    assert detail["fix_plan"]["application_approval_separate"] is True
    assert detail["fix_plan"]["scope"]["expands_to_repository_wide_repair"] is False

    assert client.get("/api/check/findings/NOPE").status_code == 422
    assert client.get("/api/check/findings/CHK-999999999999").status_code == 404


@needs_check_db
def test_stale_findings_are_retained_but_not_current(client, check_env):
    _seed_run()
    _seed_finding("CHK-AAAAAAAAAAAA", "mc-test-alpha", "STALE", "HIGH",
                  title="Retired observation", attempts=2,
                  repair_note="repair attempt failed")
    _seed_finding("CHK-BBBBBBBBBBBB", "mc-test-alpha", "OPEN", "HIGH",
                  title="Current observation")

    current = client.get("/api/check/findings").json()
    assert current["total"] == 1
    assert [item["id"] for item in current["items"]] == ["CHK-BBBBBBBBBBBB"]

    stale = client.get("/api/check/findings", params={"status": "STALE"}).json()
    assert stale["total"] == 1
    assert [item["id"] for item in stale["items"]] == ["CHK-AAAAAAAAAAAA"]

    repairs = client.get("/api/check/repairs").json()
    assert [item["id"] for item in repairs["items"]] == []

    overview = client.get("/api/check/overview").json()
    recent_ids = {item["id"] for item in overview["recent_findings"]}
    assert "CHK-AAAAAAAAAAAA" not in recent_ids
    assert "CHK-BBBBBBBBBBBB" in recent_ids


# ------------------------------------------------------------------------ repairs


@needs_check_db
def test_repairs_distinguish_pending_applied_and_failed(client, check_env):
    _seed_run()
    _seed_finding("CHK-AAAAAAAAAAAA", "mc-test-alpha", "FIXED_VERIFIED", "MEDIUM",
                  repair_commit="abc", repair_note="fixed it", verify_note="PASS")
    _seed_finding("CHK-BBBBBBBBBBBB", "mc-test-alpha", "PENDING_APPLICATION", "MEDIUM",
                  repair_commit="def", repair_note="fixed it", verify_note="PASS")
    _seed_finding("CHK-CCCCCCCCCCCC", "mc-test-alpha", "OPEN", "MEDIUM", attempts=2,
                  repair_note="tests failed", verify_note="not verified")
    _seed_finding("CHK-DDDDDDDDDDDD", "mc-test-alpha", "BLOCKED", "MEDIUM", attempts=2,
                  repair_note="attempt budget exhausted")
    _seed_finding("CHK-EEEEEEEEEEEE", "mc-test-beta", "OPEN", "LOW", title="No attempt")

    all_repairs = client.get("/api/check/repairs").json()
    assert all_repairs["total"] == 4
    by_id = {item["id"]: item for item in all_repairs["items"]}
    assert by_id["CHK-AAAAAAAAAAAA"]["state"] == "applied"
    assert by_id["CHK-AAAAAAAAAAAA"]["applied"] is True
    assert by_id["CHK-BBBBBBBBBBBB"]["state"] == "pending"
    assert by_id["CHK-BBBBBBBBBBBB"]["applied"] is False
    assert by_id["CHK-CCCCCCCCCCCC"]["state"] == "failed"
    assert by_id["CHK-DDDDDDDDDDDD"]["state"] == "blocked"

    pending = client.get("/api/check/repairs", params={"state": "pending"}).json()
    assert pending["total"] == 1 and pending["items"][0]["id"] == "CHK-BBBBBBBBBBBB"
    verified = client.get("/api/check/repairs", params={"state": "verified"}).json()
    assert verified["total"] == 2
    failed = client.get("/api/check/repairs", params={"state": "failed"}).json()
    assert failed["total"] == 1 and failed["items"][0]["id"] == "CHK-CCCCCCCCCCCC"
    assert all_repairs["application"]["supported"] is True

    detail = client.get("/api/check/repairs/CHK-AAAAAAAAAAAA").json()
    assert detail["available"] is True
    assert detail["repair"]["state"] == "applied"
    assert detail["application"]["supported"] is True
    assert detail["evidence"]["test_output"] is None
    assert "explicit approval" in detail["application"]["reason"]
    assert detail["actions"]
    assert client.get("/api/check/repairs/CHK-EEEEEEEEEEEE").status_code == 404


# ------------------------------------------------------------------------ history


@needs_check_db
def test_repair_evidence_discovers_actual_branch_and_target_change(client, check_env):
    repo = check_env["root"] / "mc-test-alpha"
    base_branch = _git(repo, "branch", "--show-current")
    baseline = _git(repo, "rev-parse", "--short", "HEAD")
    candidate = "check/2026-01-04_000000/mc-test-alpha"
    _git(repo, "checkout", "-q", "-b", candidate)
    (repo / "app.py").write_text("# alpha\nvalue = 2\n", encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "check: repair candidate")
    repair_commit = _git(repo, "rev-parse", "--short", "HEAD")
    _git(repo, "checkout", "-q", base_branch)
    (repo / "app.py").write_text("# alpha\nvalue = 3\n", encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "target moved")

    _seed_run("2026-01-04_000000")
    _seed_finding(
        "CHK-AAAAAAAAAAAA", "mc-test-alpha", "PENDING_APPLICATION", "MEDIUM",
        run_id="2026-01-04_000000", rev=baseline, repair_commit=repair_commit,
        repair_note="Changed the value.", verify_note="verifier PASS",
    )
    detail = client.get("/api/check/repairs/CHK-AAAAAAAAAAAA").json()
    assert detail["repair"]["state"] == "pending"
    assert detail["repair"]["candidate_branch"] == candidate
    assert detail["git"]["branch_exists"] is True
    assert "app.py" in detail["git"]["changed_files"]
    assert detail["git"]["diff"].startswith("diff --git")
    assert any("changed since the repair baseline" in item for item in detail["git"]["blockers"])
    assert detail["evidence"]["report_available"] is False


@needs_check_db
def test_history_pagination_filters_reports_and_analytics(client, check_env):
    _seed_run("2026-01-01_000000", started=time.time() - 300, finished=time.time() - 200)
    _seed_run("2026-01-02_000000", status="interrupted", started=time.time() - 100,
              finished=time.time() - 50)
    _seed_run("2026-01-03_000000", started=time.time() - 30, finished=time.time() - 10)
    _seed_finding("CHK-AAAAAAAAAAAA", "mc-test-alpha", "OPEN", "HIGH", run_id="2026-01-02_000000")
    _write_report(check_env["run_dir"], "2026-01-01_000000",
                  repos={"mc-test-alpha": _repo_md("mc-test-alpha")})

    history = client.get("/api/check/history", params={"limit": 1}).json()
    assert history["available"] is True
    assert history["total"] == 3
    assert len(history["items"]) == 1
    assert history["items"][0]["id"] == "2026-01-03_000000"

    interrupted = client.get("/api/check/history", params={"status": "interrupted"}).json()
    assert interrupted["total"] == 1
    assert interrupted["items"][0]["id"] == "2026-01-02_000000"

    by_repo = client.get("/api/check/history", params={"repo": "mc-test-alpha"}).json()
    assert by_repo["total"] == 2
    assert {item["id"] for item in by_repo["items"]} == {"2026-01-01_000000", "2026-01-02_000000"}

    report = client.get("/api/check/reports/2026-01-01_000000").json()
    assert report["available"] is True
    assert report["summary"]["commits_reviewed"] == 7
    assert report["files"] == ["SUMMARY.md", "mc-test-alpha.md", "summary.json"]
    assert report["repos"]["mc-test-alpha"]["files"] == 4
    assert client.get("/api/check/reports/2026-01-03_000000").status_code == 404
    assert client.get("/api/check/reports/not-a-run").status_code == 422
    assert client.get("/api/check/reports/2026-99-99_999999").status_code == 404

    summary_file = client.get("/api/check/reports/2026-01-01_000000/file",
                              params={"name": "SUMMARY.md"}).json()
    assert summary_file["content"].startswith("# CHECK")
    repo_file = client.get("/api/check/reports/2026-01-01_000000/file",
                           params={"name": "mc-test-alpha.md"}).json()
    assert repo_file["content"].startswith("# mc-test-alpha")
    bad = client.get("/api/check/reports/2026-01-01_000000/file",
                     params={"name": "../../mission_control.db"})
    assert bad.status_code in (404, 422)
    assert client.get("/api/check/reports/2026-01-01_000000/file",
                      params={"name": "missing.md"}).status_code == 404

    analytics = client.get("/api/check/history/analytics", params={"days": 365}).json()
    assert analytics["available"] is True
    assert analytics["sufficient"] is True
    assert sum(row["runs"] for row in analytics["series"]) == 3


# ------------------------------------------------------------------------ config


@needs_check_db
def test_config_is_secret_free_and_updates_through_check(client, check_env, monkeypatch):
    monkeypatch.setenv("CHECK_DSN", "postgresql://user:SUPERSECRET@localhost:5432/check")
    config = client.get("/api/check/config").json()
    assert config["available"] is True
    text = json.dumps(config)
    assert "SUPERSECRET" not in text
    assert "postgresql://" not in text
    assert config["repair"]["apply_to"] == []
    assert config["editable"]["supported"] is True
    assert "internal.example" not in text

    # The operational DSN canary above is not used by the config command:
    # Check's own command only reads/writes the TOML and returns no credentials.
    monkeypatch.setenv("CHECK_DSN", TEST_DSN)
    response = client.post("/api/check/config", json={
        "values": {"window.hours": 24, "budgets.max_verify_calls": 15, "repair.max_attempts": 3},
    })
    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["ok"] is True
    assert payload["check"]["changed"]["window.hours"] == 24
    updated = check_env["cfg"].read_text(encoding="utf-8")
    assert "hours = 24" in updated
    assert "max_verify_calls = 15" in updated
    assert "max_attempts = 3" in updated
    # Unrelated config is preserved.
    assert "include = [\"mc-test-alpha\", \"mc-test-beta\"]" in updated
    assert "apply_to = []" in updated

    before = check_env["cfg"].read_text(encoding="utf-8")
    rejected = client.post("/api/check/config", json={"values": {"repair.apply_to": ["mc-test-alpha"]}})
    assert rejected.status_code == 422
    assert check_env["cfg"].read_text(encoding="utf-8") == before
    rejected = client.post("/api/check/config", json={"values": {"window.hours": 0}})
    assert rejected.status_code in (422, 409)
    assert check_env["cfg"].read_text(encoding="utf-8") == before


# ----------------------------------------------------------------------- dispatch


@needs_check_db
def test_dispatch_validation_duplicate_prevention_and_arguments(client, check_env, monkeypatch):
    from mission_control.api import check as check_api

    # Unknown and malformed repositories are rejected before execution.
    assert client.post("/api/check/runs", json={"repos": ["not-configured"]}).status_code == 422
    assert client.post("/api/check/runs", json={"repos": ["../escape"]}).status_code == 422
    assert client.post("/api/check/runs", json={"hours": 999}).status_code == 422

    # A live Check lock is authoritative.
    monkeypatch.setattr(check_api, "_check_lock", lambda: {"held": True, "pid": os.getpid(), "alive": True})
    assert client.post("/api/check/runs", json={"repos": ["mc-test-alpha"]}).status_code == 409
    monkeypatch.setattr(check_api, "_check_lock", lambda: None)

    # In-process dispatch reservation prevents a second immediate request.
    monkeypatch.setattr(check_api, "_DISPATCH_RESERVED_UNTIL", time.time() + 30)
    assert client.post("/api/check/runs", json={"repos": ["mc-test-alpha"]}).status_code == 409
    monkeypatch.setattr(check_api, "_DISPATCH_RESERVED_UNTIL", 0.0)
    monkeypatch.setattr(check_api, "_DISPATCH_SUBMITTED_AT", 0.0)

    started = {}

    class FakeProc:
        pid = 4242

        def __init__(self, *args, **kwargs):
            started["argv"] = args[0]

    monkeypatch.setattr("mission_control.api.check.subprocess.Popen", FakeProc)
    response = client.post(
        "/api/check/runs",
        json={"repos": ["mc-test-alpha"], "review_only": True, "hours": 24},
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["accepted"] is True
    assert body["mode"] == "review-only"
    assert body["dispatch_id"]
    argv = started["argv"]
    assert "--review-only" in argv and "--hours" in argv and "24" in argv
    assert "--repo" in argv and "mc-test-alpha" in argv
    activity = client.get("/api/activity", params={"type": "integration_action", "limit": 20}).json()
    assert any(item["title"] == "Check run dispatched" for item in activity)
    # The first dispatch reserves the next attempt briefly.
    assert client.post("/api/check/runs", json={"repos": ["mc-test-alpha"]}).status_code == 409


@needs_check_db
def test_dispatch_requires_explicit_apply_authorization(client, check_env, monkeypatch):
    check_env["cfg"].write_text(
        check_env["cfg"].read_text(encoding="utf-8").replace(
            "apply_to = []", "apply_to = [\"mc-test-alpha\"]"
        ),
        encoding="utf-8",
    )

    class FakeProc:
        pid = 4243

        def __init__(self, *args, **kwargs):
            pass

    monkeypatch.setattr("mission_control.api.check.subprocess.Popen", FakeProc)
    denied = client.post("/api/check/runs", json={"repos": ["mc-test-alpha"]})
    assert denied.status_code == 422
    assert "allow_apply" in denied.text

    allowed = client.post(
        "/api/check/runs",
        json={"repos": ["mc-test-alpha"], "allow_apply": True},
    )
    assert allowed.status_code == 200
    assert allowed.json()["mode"] == "auto-apply"


@needs_check_db
def test_resume_requires_latest_interrupted_run(client, check_env, monkeypatch):
    _seed_run("2026-01-01_000000", status="completed")
    assert client.post("/api/check/runs/resume").status_code == 409
    _seed_run("2026-01-02_000000", status="interrupted", started=time.time() - 20)

    class FakeProc:
        pid = 4244

        def __init__(self, *args, **kwargs):
            pass

    monkeypatch.setattr("mission_control.api.check.subprocess.Popen", FakeProc)
    response = client.post("/api/check/runs/resume")
    assert response.status_code == 200
    assert response.json()["mode"] == "resume"
    assert response.json()["run_id"] == "2026-01-02_000000"


@needs_check_db
def test_schedule_controls_only_the_named_check_task(client, check_env, monkeypatch):
    calls = []

    class Done:
        returncode = 0
        stdout = ""
        stderr = ""

    def fake_run(cmd, **kwargs):
        calls.append(cmd)
        return Done()

    monkeypatch.setattr("mission_control.api.check.subprocess.run", fake_run)
    response = client.post("/api/check/schedule/pause")
    assert response.status_code == 200 and response.json()["enabled"] is False
    response = client.post("/api/check/schedule/enable")
    assert response.status_code == 200 and response.json()["enabled"] is True
    changes = [call for call in calls if len(call) >= 2 and call[1] == "/change"]
    assert changes
    assert all(call[2] == "/TN" and call[3] == "Check daily engineering review" for call in changes)
    assert all(call[4] in ("/disable", "/enable") for call in changes)
    assert all(len(call) == 5 for call in changes)


# ---------------------------------------------------------------- real execution


@needs_check_db
def test_real_isolated_review_only_execution_through_dispatch(client, tmp_path, monkeypatch):
    """A real Check process, real test PostgreSQL ledger, real report, no repo writes."""
    root = tmp_path / "projects"
    root.mkdir()
    repo = _make_repo(root / "mc-e2e", "mc-e2e", {"app.py": "# e2e\nvalue = 1\n"})
    head_before = _git(repo, "rev-parse", "HEAD")
    run_dir = tmp_path / "runs"
    run_dir.mkdir()
    cfg = _write_config(tmp_path / "check-e2e.toml", run_dir, root, ["mc-e2e"])
    monkeypatch.setenv("CHECK_DSN", TEST_DSN)
    monkeypatch.setenv("CHECK_RUNS_DIR", str(run_dir))
    monkeypatch.setenv("CHECK_CONFIG", str(cfg))
    monkeypatch.delenv("CHECK_CMD", raising=False)
    _ensure_schema(cfg)
    _wipe()

    response = client.post("/api/check/runs", json={"repos": ["mc-e2e"], "review_only": True})
    assert response.status_code == 200, response.text
    dispatch = response.json()
    assert dispatch["accepted"] is True
    assert dispatch["mode"] == "review-only"

    run_id = None
    deadline = time.time() + 40
    while time.time() < deadline:
        con = _pg()
        try:
            with con.cursor() as cur:
                cur.execute("SELECT id, status FROM runs ORDER BY started_at DESC LIMIT 1")
                row = cur.fetchone()
        finally:
            con.close()
        if row and row[1] in ("completed", "interrupted", "failed"):
            run_id = row[0]
            break
        time.sleep(0.25)
    assert run_id, "real Check run did not complete in time"
    assert _git(repo, "rev-parse", "HEAD") == head_before
    assert _git(repo, "status", "--porcelain") == ""
    report = run_dir / run_id / "summary.json"
    assert report.is_file()
    history = client.get("/api/check/history", params={"limit": 5}).json()
    assert history["available"] is True
    assert any(item["id"] == run_id for item in history["items"])
    report_api = client.get(f"/api/check/reports/{run_id}").json()
    assert report_api["available"] is True
    assert report_api["summary"]["run_id"] == run_id
    _wipe()


def test_capabilities_endpoint(client):
    response = client.get("/api/check/capabilities")
    assert response.status_code == 200
    body = response.json()
    assert body["available"] is True
    operations = {cap["operation"] for cap in body["capabilities"]}
    assert "check.finding.inspect" in operations
    assert "check.finding.recheck" in operations
    assert "check.finding.repair" in operations
    assert "check.finding.defer" in operations
    assert "check.finding.dismiss" in operations
    assert any("check.prompt" in op for op in operations)
    assert "check.capabilities" in operations
    # Every capability declares its contract fields.
    for cap in body["capabilities"]:
        assert "operation" in cap and "purpose" in cap
        assert "input_contract" in cap and "output_contract" in cap
        assert "required_authority" in cap and "current_availability" in cap


def test_finding_prompt_endpoint(client, check_env):
    _seed_run()
    _seed_finding("CHK-AAAAAAAAAAAA", "mc-test-alpha", "OPEN", "HIGH",
                  title="Prompt target", path="app.py", last_seen=time.time() - 10)
    response = client.get("/api/check/findings/CHK-AAAAAAAAAAAA/prompts/investigation")
    assert response.status_code == 200
    body = response.json()
    assert body["available"] is True
    assert body["kind"] == "investigation"
    assert body["finding_id"] == "CHK-AAAAAAAAAAAA"
    assert body["markdown"], "prompt markdown must be present"
    assert "CHK-AAAAAAAAAAAA" in body["markdown"]
    assert body["json_payload"]["kind"] == "investigation"
    assert body["json_payload"]["finding_id"] == "CHK-AAAAAAAAAAAA"

    # Unknown kind is rejected.
    assert client.get("/api/check/findings/CHK-AAAAAAAAAAAA/prompts/not-a-kind").status_code == 422
    assert client.get("/api/check/findings/NOPE/prompts/investigation").status_code == 422


@needs_check_db
def test_finding_recheck_endpoint(client, check_env, monkeypatch):
    _seed_run()
    now = time.time()
    _seed_finding("CHK-BBBBBBBBBBBB", "mc-test-alpha", "OPEN", "HIGH",
                  title="Recheck target", path="app.py", last_seen=now - 10)
    # Recheck is operator-initiated; no monkeypatching of Check's lock — it
    # shells out to the real check CLI which holds its own lock.
    response = client.post("/api/check/findings/CHK-BBBBBBBBBBBB/recheck")
    assert response.status_code == 200
    body = response.json()
    assert body["accepted"] is True
    assert body["operation"] == "recheck"
    assert body["finding_id"] == "CHK-BBBBBBBBBBBB"
    assert body["result"]["ok"] is True
    assert body["result"]["status"] in ("STILL_PRESENT", "NOT_REPRODUCED")
    assert body["result"]["repo"] == "mc-test-alpha"

    assert client.post("/api/check/findings/NOPE/recheck").status_code == 422
    assert client.post("/api/check/findings/CHK-999999999999/recheck").status_code == 409


@needs_check_db
def test_resolve_dispatches_workflow_but_never_applies(client, check_env, monkeypatch):
    from mission_control.api import check as check_api

    _seed_run()
    _seed_finding("CHK-AAAAAAAAAAAA", "mc-test-alpha", "OPEN", "CRITICAL",
                  confidence="medium", title="Resolution target", path="app.py")
    monkeypatch.setattr(check_api, "_check_lock", lambda: None)
    started = {}

    def fake_spawn(argv, prefix):
        started["argv"] = argv
        started["prefix"] = prefix
        return 4242, str(check_env["run_dir"] / "resolve.log"), ""

    monkeypatch.setattr(check_api, "_spawn_check", fake_spawn)

    denied = client.post(
        "/api/check/findings/CHK-AAAAAAAAAAAA/resolve", json={"authorised": False})
    assert denied.status_code == 422
    authorised = client.post(
        "/api/check/findings/CHK-AAAAAAAAAAAA/resolve", json={"authorised": True})
    assert authorised.status_code == 200, authorised.text
    body = authorised.json()
    assert body["accepted"] is True
    assert body["operation"] == "resolve"
    assert body["fix_plan"]["model"]
    assert body["fix_plan"]["application_approval_separate"] is True
    assert "resolve" in started["argv"]
    assert "apply" not in started["argv"]
    activity = client.get("/api/activity", params={"type": "integration_action", "limit": 20}).json()
    assert any(item["title"] == "Check finding resolution authorised" for item in activity)


@needs_check_db
def test_apply_requires_exact_candidate_and_explicit_confirmation(client, check_env, monkeypatch):
    from mission_control.api import check as check_api

    _seed_run()
    _seed_finding("CHK-BBBBBBBBBBBB", "mc-test-alpha", "PENDING_APPLICATION", "HIGH",
                  repair_commit="deadbee", repair_note="scoped fix",
                  verify_note="verifier PASS: regression covered", path="app.py")
    monkeypatch.setattr(check_api, "_check_lock", lambda: None)
    started = {}

    def fake_spawn(argv, prefix):
        started["argv"] = argv
        return 4243, str(check_env["run_dir"] / "apply.log"), ""

    monkeypatch.setattr(check_api, "_spawn_check", fake_spawn)

    assert client.post(
        "/api/check/findings/CHK-BBBBBBBBBBBB/apply",
        json={"commit": "deadbee", "confirm": False},
    ).status_code == 422
    assert client.post(
        "/api/check/findings/CHK-BBBBBBBBBBBB/apply",
        json={"commit": "c0ffee1", "confirm": True},
    ).status_code == 409
    response = client.post(
        "/api/check/findings/CHK-BBBBBBBBBBBB/apply",
        json={"commit": "deadbee", "confirm": True},
    )
    assert response.status_code == 200, response.text
    assert response.json()["operation"] == "apply"
    assert "--confirm" in started["argv"]
    assert "--commit" in started["argv"] and "deadbee" in started["argv"]
    activity = client.get("/api/activity", params={"type": "integration_action", "limit": 20}).json()
    assert any(item["title"] == "Check verified candidate approved for application" for item in activity)


@needs_check_db
def test_repair_authorisation_cannot_approve_an_unseen_patch(client, check_env):
    _seed_run()
    _seed_finding("CHK-CCCCCCCCCCCC", "mc-test-alpha", "OPEN", "HIGH", path="app.py")
    response = client.post(
        "/api/check/findings/CHK-CCCCCCCCCCCC/repair",
        json={"authorize_apply": True},
    )
    assert response.status_code == 422
    assert "unseen patch" in response.text


@needs_check_db
def test_workflow_endpoint_returns_check_evidence(client, check_env):
    workflow_dir = check_env["run_dir"] / "finding-workflows"
    workflow_dir.mkdir()
    payload = {
        "version": 1,
        "finding_id": "CHK-DDDDDDDDDDDD",
        "operation": "resolve",
        "state": "awaiting_approval",
        "current_phase": "candidate",
        "phases": [
            {"id": "retrieve", "label": "Retrieve", "state": "done", "detail": "ok",
             "started_at": 1.0, "finished_at": 2.0},
        ],
        "result": {"status": "PENDING_APPLICATION", "evidence": {"repair_commit": "abc1234"}},
    }
    (workflow_dir / "CHK-DDDDDDDDDDDD.json").write_text(json.dumps(payload), encoding="utf-8")
    response = client.get("/api/check/findings/CHK-DDDDDDDDDDDD/workflow")
    assert response.status_code == 200
    body = response.json()
    assert body["available"] is True
    assert body["state"] == "awaiting_approval"
    assert body["workflow"]["result"]["evidence"]["repair_commit"] == "abc1234"
    missing = client.get("/api/check/findings/CHK-EEEEEEEEEEEE/workflow").json()
    assert missing["available"] is False
