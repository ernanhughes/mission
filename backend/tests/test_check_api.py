"""Check integration tests: Mission Control views over Check's ledger.

Uses the isolated check_test database (CHECK_TEST_DSN) for Check-side data;
the Mission Control app itself runs on tmp SQLite via the standard fixtures.
No production databases are touched: CHECK_DSN is never read here.
"""
from __future__ import annotations

import json
import os
import subprocess
import tempfile
from pathlib import Path

import pytest

TEST_DSN = os.environ.get("CHECK_TEST_DSN", "")
needs_check_db = pytest.mark.skipif(not TEST_DSN, reason="CHECK_TEST_DSN not set")


def _pg():
    import psycopg

    return psycopg.connect(TEST_DSN, connect_timeout=10)


def _wipe():
    """Full wipe of the *test* database. Guarded: refuses anything that is
    not clearly a test database. Safe because CHECK_TEST_DSN is a dedicated
    disposable database — never the operational one."""
    import urllib.parse
    dbname = (urllib.parse.urlparse(TEST_DSN).path or "").lstrip("/").lower()
    if "test" not in dbname:
        raise RuntimeError(f"refusing to wipe non-test database {dbname!r}")
    con = _pg()
    try:
        with con.cursor() as cur:
            cur.execute("DELETE FROM findings")
            cur.execute("DELETE FROM runs")
        con.commit()
    finally:
        con.close()


@pytest.fixture()
def check_env(tmp_path, monkeypatch):
    run_dir = tmp_path / "runs"
    run_dir.mkdir()
    cfg = tmp_path / "check-test.toml"
    cfg.write_text(
        "[scan]\nroots = []\ninclude = ['mc-test-alpha', 'mc-test-beta']\n"
        "[window]\nhours = 48\n[repair]\nauto = true\napply_to = []\n"
        "[ai]\nbackend = 'mock'\n[run]\ndir = '%s'\nconcurrency = 1\n"
        "[store]\nbackend = 'postgres'\ndsn_env = 'CHECK_DSN'\n" % str(run_dir).replace("\\", "/"),
        encoding="utf-8",
    )
    monkeypatch.setenv("CHECK_DSN", TEST_DSN)
    monkeypatch.setenv("CHECK_RUNS_DIR", str(run_dir))
    monkeypatch.setenv("CHECK_CONFIG", str(cfg))
    monkeypatch.delenv("CHECK_CMD", raising=False)
    _wipe()
    _ensure_schema(cfg)
    yield {"run_dir": run_dir, "cfg": cfg}
    _wipe()


def _ensure_schema(cfg_path=None):
    """Apply Check's real migrations to the test database (idempotent).

    Skipped (with the suite) when no `check` entry point or no TEST_DSN exists.
    """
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
    p = subprocess.run(args,
                       capture_output=True, text=True, timeout=180, env=env)
    assert p.returncode == 0, p.stdout[-2000:] + p.stderr[-2000:]
    out = json.loads(p.stdout)
    assert out.get("ok") is True, out
    # Leave no seed rows behind: the migration itself is what is under test.
    import psycopg as _pg
    _con = _pg.connect(TEST_DSN, connect_timeout=10)
    try:
        with _con.cursor() as _cur:
            _cur.execute("DELETE FROM findings WHERE id IN ('MC-SEED-1')")
            _cur.execute("DELETE FROM runs WHERE id='mc-seed-baseline'")
        _con.commit()
    finally:
        _con.close()


def _seed_run(run_id="2026-01-01_000000", status="completed"):
    import time

    con = _pg()
    try:
        with con.cursor() as cur:
            cur.execute(
                "INSERT INTO runs (id, started_at, finished_at, status, hours, "
                "repos_discovered, repos_reviewed, findings, fixed_verified, pending, "
                "unresolved, tests_passed, tests_failed, ai_calls, ai_cost_usd) "
                "VALUES (%s,%s,%s,%s,48,2,1,2,1,1,0,3,0,5,'0.0042 (measured over 9 agent steps)') "
                "ON CONFLICT (id) DO NOTHING",
                (run_id, time.time() - 100, time.time(), status))
        con.commit()
    finally:
        con.close()


def _seed_finding(fid="CHK-AAAAAAAAAAAA", repo="mc-test-alpha", status="OPEN",
                  severity="HIGH", run_id="2026-01-01_000000"):
    con = _pg()
    try:
        with con.cursor() as cur:
            cur.execute(
                "INSERT INTO findings (id, run_id, repo, rev, severity, status, path, "
                "check_key, title, detail, reproduction, first_seen, last_seen, attempts, "
                "confidence, design_question, lens, repair_commit, repair_note, verify_note) "
                "VALUES (%s,%s,%s,'abc123',%s,%s,'m.py','k','t','d','repro',1,2,0,'high',0,'general',%s,%s,%s) "
                "ON CONFLICT (id) DO NOTHING",
                (fid, run_id, repo, severity, status,
                 "abc123" if status in ("FIXED_VERIFIED", "PENDING_APPLICATION") else None,
                 "did x" if status != "OPEN" else None,
                 "verifier ok" if status == "FIXED_VERIFIED" else None))
        con.commit()
    finally:
        con.close()


@needs_check_db
def test_status_unavailable_without_dsn(client, monkeypatch):
    monkeypatch.delenv("CHECK_DSN", raising=False)
    r = client.get("/api/check/status")
    assert r.status_code == 200
    body = r.json()
    assert body["available"] is False
    assert body["error"]


@needs_check_db
def test_status_and_overview_with_seeded_run(client, check_env):
    _seed_run()
    _seed_finding("CHK-AAAAAAAAAAAA", "mc-test-alpha", "OPEN", "HIGH")
    _seed_finding("CHK-BBBBBBBBBBBB", "mc-test-alpha", "FIXED_VERIFIED", "MEDIUM")
    r = client.get("/api/check/status")
    assert r.status_code == 200
    body = r.json()
    assert body["available"] is True
    assert body["latest_run"]["id"] == "2026-01-01_000000"
    assert body["configuration"]["apply_to"] == []
    o = client.get("/api/check/overview").json()
    assert o["available"] is True
    assert o["counts"]["by_status"]["OPEN"] == 1
    assert o["repairs"]["applied"] == 1
    assert o["repairs"]["verified"] == 1
    assert o["cost"]["total_measured"] == 0.0042


@needs_check_db
def test_repositories_lists_configured_with_ledger_counts(client, check_env):
    _seed_run()
    _seed_finding("CHK-AAAAAAAAAAAA", "mc-test-alpha", "OPEN", "HIGH")
    r = client.get("/api/check/repositories").json()
    assert r["available"] is True
    assert r["total"] == 2
    by_name = {i["name"]: i for i in r["items"]}
    assert by_name["mc-test-alpha"]["open_findings"] == 1
    assert by_name["mc-test-beta"]["open_findings"] == 0
    assert "mode" in by_name["mc-test-alpha"]


@needs_check_db
def test_findings_filter_and_detail(client, check_env):
    _seed_run()
    _seed_finding("CHK-AAAAAAAAAAAA", "mc-test-alpha", "OPEN", "HIGH")
    _seed_finding("CHK-BBBBBBBBBBBB", "mc-test-beta", "FIXED_VERIFIED", "LOW")
    items = client.get("/api/check/findings", params={"severity": "HIGH"}).json()
    assert items["total"] == 1 and items["items"][0]["id"] == "CHK-AAAAAAAAAAAA"
    f = client.get("/api/check/findings/CHK-AAAAAAAAAAAA").json()
    assert f["available"] is True and f["finding"]["id"] == "CHK-AAAAAAAAAAAA"
    assert f["run"]["id"] == "2026-01-01_000000"
    assert client.get("/api/check/findings/NOPE").status_code == 422
    assert client.get("/api/check/findings/CHK-CCCCCCCCCCCC").status_code == 404


@needs_check_db
def test_repairs_distinguish_states(client, check_env):
    _seed_run()
    _seed_finding("CHK-AAAAAAAAAAAA", "mc-test-alpha", "OPEN", "HIGH")
    _seed_finding("CHK-BBBBBBBBBBBB", "mc-test-alpha", "FIXED_VERIFIED", "MEDIUM")
    _seed_finding("CHK-CCCCCCCCCCCC", "mc-test-alpha", "PENDING_APPLICATION", "MEDIUM")
    all_items = client.get("/api/check/repairs").json()
    assert all_items["total"] == 2
    by_id = {i["id"]: i for i in all_items["items"]}
    assert by_id["CHK-BBBBBBBBBBBB"]["state"] == "applied"
    assert by_id["CHK-CCCCCCCCCCCC"]["state"] == "pending"
    pending = client.get("/api/check/repairs", params={"state": "pending"}).json()
    assert pending["total"] == 1
    d = client.get("/api/check/repairs/CHK-BBBBBBBBBBBB").json()
    assert d["available"] is True and d["repair"]["applied"] is True


@needs_check_db
def test_history_pagination_and_reports(client, check_env):
    _seed_run("2026-01-01_000000")
    _seed_run("2026-01-02_000000")
    h = client.get("/api/check/history", params={"limit": 1}).json()
    assert h["total"] >= 2 and len(h["items"]) == 1
    # DB-only runs have no report directory on disk: 404, not invented content.
    nf = client.get("/api/check/reports/2026-01-01_000000")
    assert nf.status_code == 404
    assert client.get("/api/check/reports/2026-13-99_999999").status_code == 404
    assert client.get("/api/check/reports/not-a-run").status_code == 422
    # With a real run directory, summary + per-repo files are served.
    from pathlib import Path as _P
    run_dir = _P(check_env["run_dir"]) / "2026-01-01_000000"
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "summary.json").write_text('{"summary": {"run_id": "x"}}', encoding="utf-8")
    (run_dir / "writer.md").write_text("# writer\nok\n", encoding="utf-8")
    rep = client.get("/api/check/reports/2026-01-01_000000").json()
    assert rep["available"] is True and rep["files"] == ["writer.md"]
    assert rep["summary"] == {"summary": {"run_id": "x"}}
    one = client.get("/api/check/reports/2026-01-01_000000/file",
                     params={"name": "SUMMARY.md"})
    assert one.status_code == 404  # only listed files exist
    two = client.get("/api/check/reports/2026-01-01_000000/file",
                     params={"name": "writer.md"})
    assert two.json()["content"].startswith("# writer")
    bad = client.get("/api/check/reports/2026-01-01_000000/file",
                     params={"name": "../../mission_control.db"})
    assert bad.status_code in (404, 422)


@needs_check_db
def test_config_exposes_no_credentials(client, check_env, monkeypatch):
    monkeypatch.setenv("CHECK_DSN", "postgresql://user:SUPERSECRET@localhost:5432/check")
    c = client.get("/api/check/config").json()
    assert c["available"] is True
    text = json.dumps(c)
    assert "SUPERSECRET" not in text and "postgresql://" not in text
    assert c["store"]["backend"] == "postgres"
    assert c["repair"]["apply_to"] == []


@needs_check_db
def test_dispatch_validates_and_detects_busy(client, check_env, monkeypatch):
    # Unknown repos and bad names are rejected before anything runs.
    r = client.post("/api/check/runs", json={"repos": ["not-configured"]})
    assert r.status_code == 422
    r = client.post("/api/check/runs", json={"repos": ["../escape"]})
    assert r.status_code == 422
    # A live lock file means another run is active.
    lock = check_env["run_dir"] / ".lock"
    lock.write_text(str(os.getpid()), encoding="utf-8")
    r = client.post("/api/check/runs", json={"repos": ["mc-test-alpha"]})
    assert r.status_code == 409
    lock.unlink()
    # Spawn path is exercised with a stubbed process (no real run started).
    started = {}

    class FakeProc:
        pid = 4242

        def __init__(self, *a, **k):
            started["argv"] = a[0]

    monkeypatch.setattr("mission_control.api.check.subprocess.Popen", FakeProc)
    r = client.post("/api/check/runs",
                    json={"repos": ["mc-test-alpha"], "review_only": True})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["accepted"] is True and body["mode"] == "review-only"
    assert "--review-only" in started["argv"] and "--repo" in started["argv"]
    # Resume uses the same guarded spawn path.
    r = client.post("/api/check/runs/resume")
    assert r.status_code == 200 and r.json()["mode"] == "resume"


@needs_check_db
def test_schedule_controls_only_the_check_task(client, check_env, monkeypatch):
    calls = []

    class Done:
        returncode = 0
        stdout = ""
        stderr = ""

    def fake_run(cmd, **kwargs):
        calls.append(cmd)
        return Done()

    monkeypatch.setattr("mission_control.api.check.subprocess.run", fake_run)
    r = client.post("/api/check/schedule/pause")
    assert r.status_code == 200 and r.json()["enabled"] is False
    r = client.post("/api/check/schedule/enable")
    assert r.status_code == 200 and r.json()["enabled"] is True
    assert calls and all(c[1] == "/change" and c[2] == "/TN"
                         and c[3] == "Check daily engineering review"
                         for c in (x for x in calls))
    assert all(len(c) == 5 for c in calls)
