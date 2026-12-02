from __future__ import annotations

import pytest

from mission_control.api import health

pytestmark = pytest.mark.long


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("http://127.0.0.1:7426", "http://127.0.0.1:7426"),
        ("http://localhost:7426/", "http://localhost:7426"),
    ],
)
def test_workbench_restart_accepts_loopback_origin(value: str, expected: str) -> None:
    assert health._validate_workbench_url(value) == expected


@pytest.mark.parametrize(
    "value",
    [
        "https://127.0.0.1:7426",
        "http://example.com:7426",
        "http://127.0.0.1:7426/path",
        "http://user@127.0.0.1:7426",
        "http://127.0.0.1:7426?x=1",
        "http://127.0.0.1",
        "not a URL",
    ],
)
def test_workbench_restart_rejects_non_origin_url(value: str) -> None:
    with pytest.raises(health.HTTPException) as exc:
        health._validate_workbench_url(value)
    assert exc.value.status_code == 422


def test_restart_passes_workbench_url_only_to_replacement_process(
    client, monkeypatch: pytest.MonkeyPatch
) -> None:
    captured: dict = {}
    monkeypatch.setenv("MISSION_CONTROL_WORKBENCH_URL", "http://127.0.0.1:7420")

    def fake_popen(*args, **kwargs):
        captured.update(kwargs)

    class NoopTimer:
        def __init__(self, *_args, **_kwargs):
            pass

        def start(self):
            pass

    monkeypatch.setattr(health.subprocess, "Popen", fake_popen)
    monkeypatch.setattr(health.threading, "Timer", NoopTimer)
    response = client.post(
        "/api/restart",
        json={"workbench_url": "http://127.0.0.1:7426"},
        headers={"X-Mission-Control-Request": "1"},
    )

    assert response.status_code == 202
    assert captured["env"]["MISSION_CONTROL_WORKBENCH_URL"] == "http://127.0.0.1:7426"
    assert __import__("os").environ["MISSION_CONTROL_WORKBENCH_URL"] == "http://127.0.0.1:7420"


def test_restart_rejects_external_workbench_url_before_spawning(
    client, monkeypatch: pytest.MonkeyPatch
) -> None:
    spawned = False

    def fake_popen(*_args, **_kwargs):
        nonlocal spawned
        spawned = True

    monkeypatch.setattr(health.subprocess, "Popen", fake_popen)
    response = client.post(
        "/api/restart",
        json={"workbench_url": "http://example.com:7426"},
        headers={"X-Mission-Control-Request": "1"},
    )

    assert response.status_code == 422
    assert not spawned
