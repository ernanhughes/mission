from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

from helpers import open_client
from mission_control.config import RuntimeSettings
from mission_control.rein.actions import dedupe_key_for
from mission_control.rein.catalogue import load_individual_records
from mission_control.rein.queue import build_queue
from mission_control.rein.refresh import load_status, run_refresh


def _digest() -> str:
    snapshot = json.loads(
        (
            Path(__file__).resolve().parents[1]
            / "mission_control"
            / "rein_data"
            / "rein_snapshot.json"
        ).read_text(encoding="utf-8")
    )
    return str(snapshot["digest"])


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=1), encoding="utf-8")


def _rein_settings(runtime: RuntimeSettings, tmp_path: Path) -> RuntimeSettings:
    eco = tmp_path / "ecosystem"
    consumer = tmp_path / "consumer"
    outcomes = tmp_path / "research-outcomes.jsonl"
    _write_json(
        eco / "capabilities.json",
        {
            "generated_at": "2026-11-25T13:27:53Z",
            "schema_version": "1.0.0",
            "capabilities": [
                {
                    "id": "cap-a",
                    "name": "Capability A",
                    "repository": "next",
                    "operational_status": "tested-not-demonstrated",
                    "maturity": "implemented",
                    "accessibility": ["library"],
                    "description": "Capability A description",
                    "evidence": [{"kind": "source", "path": "src/a.py", "symbols": ["a"], "detail": "source"}],
                    "functionality": {"dependencies": ["dep-a"], "accomplishes": "does A"},
                    "limitations": {},
                },
                {
                    "id": "cap-b",
                    "name": "Capability B",
                    "repository": "next",
                    "operational_status": "source-inspected-only",
                    "maturity": "implemented",
                    "accessibility": ["library"],
                    "description": "Capability B description",
                    "evidence": [],
                    "functionality": {"dependencies": [], "accomplishes": "does B"},
                    "limitations": {},
                },
            ],
        },
    )
    _write_json(
        eco / "opportunities.json",
        {
            "generated_at": "2026-11-23T21:34:41Z",
            "schema_version": "1.0.0",
            "opportunities": [
                {
                    "opportunity_id": "opp-a",
                    "repository": "next",
                    "title": "Opportunity A",
                    "category": "missing-integration",
                    "status": "proposed",
                    "confidence": "high",
                    "gap": "not wired",
                    "description": "Opportunity A description",
                    "desired_outcome": "wire it",
                    "suggested_action": "add a bounded integration",
                    "unknowns": ["consumer unknown"],
                    "head_sha": "abc123",
                    "stale": False,
                    "stale_reason": "",
                }
            ],
            "underutilized": [
                {
                    "capability_id": "cap-a",
                    "repository": "next",
                    "name": "Capability A",
                    "reason": "implemented but no usage recipe recorded",
                    "rule": "no-invocation-recipe",
                    "confidence": "low",
                }
            ],
        },
    )
    _write_json(
        consumer / "manifest.json",
        {
            "sources": [
                {
                    "repository": "next",
                    "head_sha": "abc123",
                    "stale": True,
                    "stale_reason": "source changed since inspection",
                }
            ]
        },
    )
    outcomes.write_text("", encoding="utf-8")
    return replace(
        runtime,
        inspect_ecosystem_dir=eco,
        inspect_dir=consumer,
        rein_research_outcomes=outcomes,
        rein_workspace_dir=tmp_path,
        rein_checkout_dir=tmp_path / "rein",
        rein_refresh_store=tmp_path / "rein" / "evidence-local" / "refresh-jobs",
    )


def test_individual_records_preserve_provenance_and_do_not_invent_consumer(tmp_path: Path, runtime: RuntimeSettings) -> None:
    settings = _rein_settings(runtime, tmp_path)
    data = load_individual_records(settings)
    assert data["available"] is True
    assert data["counts"]["capability_records"] == 2
    assert data["counts"]["tested_not_demonstrated"] == 1
    assert data["counts"]["opportunity_records"] == 1
    caps = [item for item in data["items"] if item["kind"] == "capability"]
    opps = [item for item in data["items"] if item["kind"] == "opportunity"]
    assert {item["id"] for item in caps} == {"cap-a", "cap-b"}
    assert opps[0]["repository"] == "next"
    assert opps[0]["current_consumer"] is None
    assert "not recorded" in opps[0]["current_consumer_note"].lower()
    assert caps[0]["evidence"][0]["path"] == "src/a.py"
    assert caps[0]["revision"] == "abc123"
    assert caps[0]["integration_gap"] == "implemented but no usage recipe recorded"


def test_missing_individual_source_is_explicit(tmp_path: Path, runtime: RuntimeSettings) -> None:
    settings = replace(
        runtime,
        inspect_ecosystem_dir=tmp_path / "missing",
        rein_research_outcomes=tmp_path / "missing.jsonl",
    )
    data = load_individual_records(settings)
    assert data["available"] is False
    assert data["items"] == []
    assert "individual-record projection" in data["limitations"][0]


def test_queue_excludes_history_preserves_negative_and_links_pending(tmp_path: Path, runtime: RuntimeSettings) -> None:
    snapshot = {
        "digest": "digest-1",
        "observed_at": "2026-11-30",
        "source": "fixture",
        "attention": [
            {"id": "fixed-one", "state": "fixed", "note": "closed"},
            {"id": "open-blocked", "state": "blocked", "note": "needs review"},
            {"id": "neg-result", "state": "regression", "note": "negative retained"},
        ],
        "portfolio": [
            {"repo": "clean", "head": "a", "verdict": "confirmed_clean", "detail": "", "depth": "deep"},
            {"repo": "broken", "head": "b", "verdict": "methodological_defect", "detail": "defect", "depth": "deep"},
        ],
    }
    catalogue = {
        "contract": "fixture",
        "items": [
            {
                "kind": "opportunity",
                "id": "opp-a",
                "repository": "next",
                "title": "Opportunity A",
                "category": "missing-integration",
                "status": "proposed",
                "confidence": "high",
                "integration_gap": "not wired",
                "description": "desc",
                "revision": "1",
                "stale": False,
                "stale_reason": "",
                "blockers": [],
            }
        ],
    }
    research = {
        "contract": "fixture",
        "items": [
            {"id": "r-negative", "outcome_id": "r-negative", "disposition": "REGRESSION", "limitations": ["kept"]},
            {"id": "r-nochange", "outcome_id": "r-nochange", "disposition": "NO_CHANGE", "limitations": []},
        ],
    }
    pending = [
        {
            "id": "rein-action-1",
            "source_kind": "attention",
            "source_finding_id": "open-blocked",
            "status": "pending",
            "stale": False,
        }
    ]
    queue = build_queue(
        snapshot=snapshot,
        catalogue=catalogue,
        research=research,
        pending_actions=pending,
        refresh=None,
    )
    ids = {item["id"] for item in queue["items"]}
    assert "attention:fixed-one" not in ids
    assert "portfolio:clean" not in ids
    assert "research:r-nochange" not in ids
    by_id = {item["id"]: item for item in queue["items"]}
    assert by_id["attention:open-blocked"]["pending_action_id"] == "rein-action-1"
    assert by_id["attention:neg-result"]["negative_result"] is True
    assert by_id["attention:neg-result"]["action_category"] == "REASSESS"
    assert by_id["research:r-negative"]["negative_result"] is True
    assert by_id["research:r-negative"]["bucket"] == "research_opportunity"
    assert by_id["portfolio:broken"]["bucket"] == "corrective"
    assert queue["counts"]["excluded_historical"]["attention_historical"] == 1
    assert queue["counts"]["excluded_historical"]["portfolio_completed"] == 1
    assert queue["counts"]["excluded_historical"]["research_no_change"] == 1


def test_refresh_success_preserves_previous_and_failure_never_replaces_it(
    tmp_path: Path, runtime: RuntimeSettings, monkeypatch
) -> None:
    settings = replace(runtime, data_dir=tmp_path / "data")
    payload = {
        "contract": "rein-readonly-refresh-v1",
        "status": "completed",
        "observed_at": "2026-12-03",
        "started_at": "2026-12-03T00:00:00+00:00",
        "finished_at": "2026-12-03T00:00:01+00:00",
        "source": "fixture read-only observation",
        "activation": {
            "read_only_scheduling": "active",
            "continuous_readonly": "active",
            "protected_execution": "blocked",
            "hosted_investigation": "blocked",
            "v3_promotion": "blocked",
        },
        "coverage": {
            "campaign": "bounded-6",
            "requested": 6,
            "succeeded": 6,
            "failed": 0,
            "models_invoked": False,
            "investigations_executed": False,
            "repairs_executed": False,
            "inventory_refreshed": False,
        },
        "repos": [
            {"repo": "next", "head": "4d971f5", "previous_head": "e86c5b3", "head_changed": True}
        ],
        "errors": [],
        "digest": "refresh-digest-1",
    }
    monkeypatch.setattr("mission_control.rein.refresh._invoke_script", lambda _settings: dict(payload))
    first = run_refresh(settings)
    assert first["attempt"]["status"] == "completed"
    latest_path = settings.data_dir / "rein" / "rein_refresh.json"
    first_latest = json.loads(latest_path.read_text(encoding="utf-8"))
    assert first_latest["refresh_id"].startswith("rein-refresh-")
    assert first_latest["assessment"]["digest"] == _digest()

    second_payload = dict(payload)
    second_payload["observed_at"] = "2026-12-04"
    second_payload["digest"] = "refresh-digest-2"
    monkeypatch.setattr("mission_control.rein.refresh._invoke_script", lambda _settings: dict(second_payload))
    run_refresh(settings)
    previous = json.loads((settings.data_dir / "rein" / "rein_refresh.previous.json").read_text(encoding="utf-8"))
    assert previous["digest"] == "refresh-digest-1"

    def fail(_settings):
        raise RuntimeError("runner unavailable")

    monkeypatch.setattr("mission_control.rein.refresh._invoke_script", fail)
    failed = run_refresh(settings)
    assert failed["last_attempt_failed"] is True
    assert failed["attempt"]["last_error"] == "runner unavailable"
    still_latest = json.loads(latest_path.read_text(encoding="utf-8"))
    assert still_latest["digest"] == "refresh-digest-2"
    status = load_status(settings)
    assert "Last refresh attempt failed" in status["status_text"]
    assert status["old_evidence_presented_as_current"] is False


def test_activation_rejection_does_not_replace_latest_success(
    tmp_path: Path, runtime: RuntimeSettings, monkeypatch
) -> None:
    settings = replace(runtime, data_dir=tmp_path / "data")
    good = {
        "contract": "rein-readonly-refresh-v1",
        "status": "completed",
        "observed_at": "2026-12-03",
        "activation": {
            "read_only_scheduling": "active",
            "continuous_readonly": "active",
            "protected_execution": "blocked",
            "hosted_investigation": "blocked",
            "v3_promotion": "blocked",
        },
        "coverage": {
            "succeeded": 6,
            "models_invoked": False,
            "investigations_executed": False,
            "repairs_executed": False,
            "inventory_refreshed": False,
        },
        "repos": [],
        "digest": "good",
    }
    monkeypatch.setattr("mission_control.rein.refresh._invoke_script", lambda _settings: dict(good))
    run_refresh(settings)
    bad = dict(good)
    bad = {**bad, "activation": {**good["activation"], "protected_execution": "active"}}
    monkeypatch.setattr("mission_control.rein.refresh._invoke_script", lambda _settings: dict(bad))
    result = run_refresh(settings)
    assert result["last_attempt_failed"] is True
    assert "activation restriction failed" in result["attempt"]["last_error"]
    latest = json.loads((settings.data_dir / "rein" / "rein_refresh.json").read_text(encoding="utf-8"))
    assert latest["digest"] == "good"


def _action_payload(state: str = "methodological_defect") -> dict:
    return {
        "source_kind": "portfolio",
        "source_finding_id": "next",
        "source_snapshot_digest": _digest(),
        "source_snapshot_observed_at": "2026-11-30",
        "source_snapshot_source": "fixture source",
        "repository": "next",
        "revision": "e86c5b3",
        "source_state": state,
        "category": "REPAIR",
        "title": "next — methodological defect",
        "description": "Repair the recorded defect with regression evidence.",
        "evidence": ["INV-001 D 21/43"],
        "engineering_prompt": "# REIN engineering action prompt\nfixture",
        "dependencies": ["Derived: regression coverage"],
        "blockers": [],
        "required_permissions": ["Human review before any repository change"],
        "expected_outcome": "Defect corrected with evidence.",
        "acceptance_criteria": ["Regression test passes", "Snapshot provenance retained"],
        "created_by": "test-operator",
    }


def test_pending_action_persists_deduplicates_and_marks_stale(tmp_path: Path, runtime: RuntimeSettings) -> None:
    settings = _rein_settings(runtime, tmp_path)
    with open_client(settings) as client:
        created = client.post("/api/rein/actions", json=_action_payload())
        assert created.status_code == 200, created.text
        body = created.json()
        assert body["status"] == "completed"
        action_id = body["action_id"]
        assert body["action"]["status"] == "pending"
        assert body["action"]["approval"]["approved"] is False
        duplicate = client.post("/api/rein/actions", json=_action_payload())
        assert duplicate.status_code == 200
        assert duplicate.json()["status"] == "duplicate"
        assert duplicate.json()["action_id"] == action_id
        listed = client.get("/api/rein/actions").json()
        assert listed["counts"]["pending"] == 1
        assert listed["items"][0]["approval"]["dispatchable"] is False

        # Pending is not approval: an approval-style status is refused.
        illegal = client.patch(
            f"/api/rein/actions/{action_id}",
            json={"status": "approved", "actor": "reviewer", "reason": "no"},
        )
        assert illegal.status_code == 422
        deferred = client.patch(
            f"/api/rein/actions/{action_id}",
            json={"status": "deferred", "actor": "reviewer", "reason": "needs budget"},
        )
        assert deferred.status_code == 200
        assert deferred.json()["action"]["status"] == "deferred"
        reopened = client.patch(
            f"/api/rein/actions/{action_id}",
            json={"status": "pending", "actor": "reviewer", "reason": "reopened"},
        )
        assert reopened.status_code == 200
        assert reopened.json()["action"]["status"] == "pending"

        # A read-only observation with a newer repo HEAD makes the action stale
        # without changing the assessment snapshot digest.
        _write_json(
            settings.data_dir / "rein" / "rein_refresh.json",
            {
                "contract": "rein-readonly-refresh-v1",
                "status": "completed",
                "observed_at": "2026-12-03",
                "repos": [{"repo": "next", "head": "4d971f5"}],
            },
        )
        stale = client.get("/api/rein/actions").json()["items"][0]
        assert stale["stale"] is True
        assert "Repository revision changed" in stale["reasons"][0]

    # Same database + settings: persistence survives a new application process.
    with open_client(settings) as client:
        persisted = client.get("/api/rein/actions").json()
        assert persisted["total"] == 1
        assert persisted["items"][0]["id"] == action_id
        assert persisted["items"][0]["stale"] is True


def test_stale_digest_and_dispatch_are_rejected_without_execution(tmp_path: Path, runtime: RuntimeSettings) -> None:
    settings = _rein_settings(runtime, tmp_path)
    with open_client(settings) as client:
        stale = _action_payload()
        stale["source_snapshot_digest"] = "old-digest"
        response = client.post("/api/rein/actions", json=stale)
        assert response.status_code == 422
        assert "digest is not current" in response.text
        dispatch = client.get("/api/rein/dispatch").json()
        assert dispatch["status"] == "blocked"
        assert dispatch["dispatch_available"] is False
        assert dispatch["route"] is None
        assert any(route["qualified"] is False for route in dispatch["inspected_routes"])
        assert dispatch["safe_handoff"]["is_dispatch"] is False


def test_individual_records_api_exposes_proposal_refs_and_limitations(tmp_path: Path, runtime: RuntimeSettings) -> None:
    settings = _rein_settings(runtime, tmp_path)
    with open_client(settings) as client:
        response = client.get("/api/rein/opportunities?kind=opportunity")
        assert response.status_code == 200
        data = response.json()
        assert data["available"] is True
        assert data["total"] == 1
        item = data["items"][0]
        assert item["id"] == "opp-a"
        assert item["proposal_refs"] == []
        assert item["current_consumer"] is None
        assert any("Current consumer is not exposed" in line for line in data["limitations"])
        caps = client.get("/api/rein/opportunities?kind=capability").json()
        assert caps["total"] == 2
        assert caps["counts"]["tested_not_demonstrated"] == 1


def test_action_store_dedupe_key_is_stable() -> None:
    first = dedupe_key_for("portfolio", "next", "digest", "REPAIR")
    second = dedupe_key_for("portfolio", "next", "digest", "REPAIR")
    assert first == second
    assert len(first) == 24
