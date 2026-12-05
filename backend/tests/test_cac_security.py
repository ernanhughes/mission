"""CAC security and evidence regression tests."""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

import pytest

from mission_control.api.cac import _parse_ts, _probe_health, _qualification, _repo_state_for, _stale


def _iso(dt: datetime) -> str:
    return dt.isoformat().replace("+00:00", "Z")


def test_probe_health_rejects_redirect():
    # Simulate a redirect by making urlopen raise an HTTPError 302.
    import urllib.error

    class FakeResponse:
        status = 302
        headers = {"Location": "http://127.0.0.1:9999/secret"}

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    with patch("mission_control.api.cac.urllib.request.build_opener") as m:
        opener = m.return_value
        opener.open.side_effect = urllib.error.HTTPError(
            "http://127.0.0.1:8790/api/health", 302, "Found", {}, None)
        result = _probe_health("http://127.0.0.1:8790/api/health")
    assert result["status"] == "unknown"


def test_probe_health_rejects_non_loopback():
    result = _probe_health("http://example.com/health")
    assert result["status"] == "unknown"
    assert "non-loopback" in (result.get("reason") or "")


def test_malformed_timestamp_is_stale():
    now = datetime.now(timezone.utc)
    assert _stale("not-a-timestamp", now) is True
    assert _stale("2026-01-01T00:00:00", now) is True  # naive


def test_valid_future_timestamp_not_stale():
    now = datetime.now(timezone.utc)
    future = (now + timedelta(days=1)).isoformat().replace("+00:00", "Z")
    assert _stale(future, now) is False


def test_qualification_does_not_inherit_claimed_level():
    manifest = {
        "conformance": {"level_claim": 5, "qualification_basis": "self-reported"},
    }
    repo_state = {"qualification": "verified"}
    q = _qualification(manifest, repo_state, None)
    assert q["independent_level"] is None
    assert q["claimed_level"] == 5


def test_qualification_null_repo_state():
    manifest = {"conformance": {"level_claim": 3}}
    q = _qualification(manifest, None, None)
    assert q["independent_level"] is None


def test_repo_state_empty_path():
    assert _repo_state_for("", None) is None