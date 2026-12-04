from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

from helpers import open_client
from mission_control.config import RuntimeSettings
from mission_control.rein.consumers import annotate_catalogue, load_consumer_evidence
from mission_control.rein.coverage import classify_repo, coverage_from_receipt
from mission_control.rein.queue import build_queue
from mission_control.rein.research import load_research_records


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload), encoding="utf-8")


def _repo(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)
    (path / ".git").mkdir(exist_ok=True)


def test_repository_classification_covers_actual_blockers(tmp_path: Path) -> None:
    cases = {
        "absent": dict(
            repo="absent", verdict="inventoried", depth="survey", snapshot_head="a",
            exists=False, is_git=False, observed=None, survey=None,
        ),
        "not-git": dict(
            repo="not-git", verdict="inventoried", depth="survey", snapshot_head="a",
            exists=True, is_git=False, observed=None, survey=None,
        ),
        "survey-no-artifacts": dict(
            repo="survey-no-artifacts", verdict="inventoried", depth="survey", snapshot_head="a",
            exists=True, is_git=True, observed={"status": "observed", "head": "a"}, survey={"eval_files": 0, "claim_docs": 0},
        ),
        "survey-artifacts": dict(
            repo="survey-artifacts", verdict="inventoried", depth="survey", snapshot_head="a",
            exists=True, is_git=True, observed={"status": "observed", "head": "a"}, survey={"eval_files": 2, "claim_docs": 1},
        ),
        "activation": dict(
            repo="stephanie", verdict="unresolved", depth="deep", snapshot_head="a",
            exists=True, is_git=True, observed={"status": "observed", "head": "b"}, survey=None,
        ),
        "config": dict(
            repo="translator", verdict="confirmed_clean", depth="deep", snapshot_head="a",
            exists=True, is_git=True, observed={"status": "observed", "head": "b"}, survey=None,
        ),
        "missing-evidence": dict(
            repo="writer", verdict="original_justified+blocked", depth="deep", snapshot_head="a",
            exists=True, is_git=True, observed={"status": "observed", "head": "b"}, survey=None,
        ),
    }
    results = {name: classify_repo(**kwargs) for name, kwargs in cases.items()}
    assert results["absent"]["primary_blocker"] == "unavailable_repo"
    assert results["not-git"]["primary_blocker"] == "unsupported_structure"
    assert results["survey-no-artifacts"]["primary_blocker"] == "missing_evidence"
    assert results["survey-artifacts"]["primary_blocker"] == "missing_instrument"
    assert results["activation"]["primary_blocker"] == "activation_restriction"
    assert results["config"]["primary_blocker"] == "configuration"
    assert results["missing-evidence"]["primary_blocker"] == "missing_evidence"
    assert results["survey-artifacts"]["assessment_blocker"] == "missing_instrument"
    assert results["survey-artifacts"]["observation_blocker"] == "none"
    assert results["survey-artifacts"]["assessed"] is False
    assert results["survey-artifacts"]["assessed_at_current_revision"] is False


def test_coverage_never_upgrades_observation_or_survey_to_assessment(tmp_path: Path) -> None:
    for name in ("one", "two", "three"):
        _repo(tmp_path / name)
    snapshot = {
        "portfolio": [
            {"repo": "one", "head": "aaa", "verdict": "inventoried", "depth": "survey"},
            {"repo": "two", "head": "bbb", "verdict": "inventoried", "depth": "survey"},
            {"repo": "three", "head": "ccc", "verdict": "inventoried", "depth": "survey"},
        ]
    }
    receipt = {
        "observed_at": "2026-12-04",
        "digest": "refresh",
        "coverage": {"campaign": "portfolio-accessible-batches"},
        "repos": [
            {"repo": "one", "head": "aaa", "status": "observed"},
            {"repo": "two", "head": "bbb", "status": "observed"},
            {"repo": "three", "head": "", "status": "failed"},
        ],
    }
    result = coverage_from_receipt(
        snapshot,
        receipt,
        survey_index={"one": {"eval_files": 1, "claim_docs": 1}},
        workspace=tmp_path,
    )
    assert result["counts"]["repos_total"] == 3
    assert result["counts"]["observed"] == 2
    assert result["counts"]["assessed"] == 0
    assert result["counts"]["assessed_at_current_revision"] == 0
    assert result["counts"]["independently_verified"] == 0
    assert result["rows"][0]["coverage_level"] == "observed"
    assert result["rows"][0]["assessment_blocker"] == "missing_instrument"
    assert result["rows"][2]["observation_blocker"] == "implementation_defect"


def test_research_discoveries_are_exact_jsonl_rows_not_aggregates(
    tmp_path: Path, runtime: RuntimeSettings
) -> None:
    path = tmp_path / "research-outcomes.jsonl"
    rows = [
        {
            "outcome_id": "discovery-arxiv:1",
            "research_id": "arxiv:1",
            "disposition": "PENDING_ASSESSMENT",
            "hypothesis": "A discovery hypothesis",
            "consumer": "books_and_stephanie",
            "actual_results": {
                "books": [
                    {
                        "book_id": "memory",
                        "chapter": "16-chapter",
                        "potential_action": "INVESTIGATE",
                        "knowledge_delta": "new",
                    }
                ],
                "stephanie": {"target": "memory", "classification": "integration_gap"},
            },
            "independent_verification": {"required": True, "status": "blocked"},
            "limitations": ["abstract-level evidence"],
            "observed_at": "2026-11-30T00:00:00+00:00",
        },
        {
            "outcome_id": "W2-C08-real-001",
            "research_id": "arxiv:2",
            "disposition": "REGRESSION",
            "hypothesis": "An outcome hypothesis",
            "consumer": "stephanie",
            "actual_results": {"A": {"success": 1, "total": 2}},
            "independent_verification": {"required": True, "status": "blocked"},
            "limitations": ["single run"],
            "observed_at": "2026-11-30T00:00:00+00:00",
        },
    ]
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")
    settings = replace(runtime, rein_research_outcomes=path)
    data = load_research_records(settings)
    assert data["total"] == 2
    assert data["discovery_total"] == 1
    assert data["counts"]["discoveries"] == 1
    discovery = data["discoveries"][0]
    assert discovery["id"] == "discovery-arxiv:1"
    assert discovery["source"] == "arxiv:1"
    assert discovery["project_applicability"]["books"][0]["book_id"] == "memory"
    assert discovery["project_applicability"]["stephanie"]["target"] == "memory"
    assert discovery["assessment_status"] == "PENDING_ASSESSMENT"
    assert discovery["recommended_disposition"].startswith("investigate")
    assert data["items"][1]["discovery_state"] == "rejected_or_deferred"


def test_consumer_map_separates_observed_and_potential(tmp_path: Path, runtime: RuntimeSettings) -> None:
    consumer = tmp_path / "consumer"
    _write_json(
        consumer / "consumer-map.json",
        {
            "contract": "inspect-consumer-map-v1",
            "generated_at": "2026-12-04",
            "counts": {"capabilities": 1, "with_observed_consumer": 1, "no_observed_consumer": 0},
            "records": [
                {
                    "capability_id": "cap-a",
                    "repository": "next",
                    "observed_consumers": [
                        {"repository": "mission", "consumer_capability_id": "next-adapter"}
                    ],
                    "potential_consumers": [],
                    "actual_use": {"usage_record": True, "invocation_status": "verified-path"},
                    "utilisation_status": "observed-cross-repo-consumer",
                    "confidence": "high",
                    "limitations": [],
                }
            ],
            "source": {},
            "limitations": [],
        },
    )
    _write_json(
        consumer / "integration-opportunities.json",
        {
            "contract": "inspect-integration-opportunities-v1",
            "counts": {"opportunities": 0},
            "items": [],
        },
    )
    settings = replace(runtime, inspect_dir=consumer)
    evidence = load_consumer_evidence(settings)
    assert evidence["available"] is True
    assert evidence["counts"]["with_observed_consumer"] == 1
    catalogue = {
        "available": True,
        "items": [
            {"kind": "capability", "id": "cap-a", "repository": "next", "status": "tested-not-demonstrated", "revision": "abc"}
        ],
    }
    annotated = annotate_catalogue(catalogue, evidence)
    mapping = annotated["items"][0]["consumer_map"]
    assert mapping["available"] is True
    assert len(mapping["observed_consumers"]) == 1
    assert mapping["potential_consumers"] == []


def test_queue_adds_coverage_and_capability_integration_without_duplicates() -> None:
    snapshot = {
        "digest": "d",
        "observed_at": "2026-11-30",
        "source": "snapshot",
        "attention": [],
        "portfolio": [{"repo": "one", "head": "aaa", "verdict": "inventoried", "depth": "survey"}],
        "workflows": [],
    }
    catalogue = {
        "items": [
            {
                "kind": "capability",
                "id": "cap-a",
                "source_finding_id": "next:cap-a",
                "repository": "next",
                "title": "Cap A",
                "status": "tested-not-demonstrated",
                "revision": "abc",
                "stale": False,
                "stale_reason": "",
            }
        ]
    }
    coverage = {
        "contract": "rein-coverage-v1",
        "counts": {"observed": 1},
        "rows": [
            {
                "repo": "one",
                "current_head": "aaa",
                "assessed_at_current_revision": False,
                "primary_blocker": "missing_evidence",
                "blocker_label": "Missing evidence",
                "blocker_detail": "No evidence.",
                "coverage_level": "observed",
                "observed": True,
                "revision_changed": False,
            }
        ],
    }
    consumer = {
        "contract": "inspect-consumer-map-v1",
        "counts": {},
        "integration_opportunities": [
            {
                "id": "OPP-1",
                "owner_repository": "next",
                "capability_id": "cap-a",
                "title": "Integrate A",
                "gap": "not wired",
                "potential_consumer": "mission",
                "confidence": "high",
                "evidence": [{"path": "p", "detail": "d"}],
                "limitations": [],
            }
        ],
    }
    queue = build_queue(
        snapshot=snapshot,
        catalogue=catalogue,
        research={"items": []},
        pending_actions=[],
        refresh=None,
        coverage=coverage,
        consumer_evidence=consumer,
    )
    coverage_items = [item for item in queue["items"] if item["bucket"] == "coverage_gap"]
    integration_items = [item for item in queue["items"] if item["source_kind"] == "capability"]
    assert len(coverage_items) == 1
    assert coverage_items[0]["source_finding_id"] == "one"
    assert len(integration_items) == 1
    assert integration_items[0]["source_finding_id"] == "next:cap-a"
    assert queue["counts"]["coverage_gaps"] == 1
    assert queue["counts"]["capability_integration_items"] == 1
    # A second queue pass over the same sources does not duplicate ids.
    queue2 = build_queue(
        snapshot=snapshot,
        catalogue=catalogue,
        research={"items": []},
        pending_actions=[],
        refresh=None,
        coverage=coverage,
        consumer_evidence=consumer,
    )
    assert [item["id"] for item in queue["items"]] == [item["id"] for item in queue2["items"]]


def test_capability_action_binding_pending_dedup_and_approval_restriction(
    runtime: RuntimeSettings,
) -> None:
    from mission_control.rein.refresh import latest_success_path

    _write_json(
        latest_success_path(runtime),
        {
            "contract": "rein-readonly-refresh-v1",
            "status": "completed",
            "observed_at": "2026-12-04",
            "repos": [{"repo": "next", "head": "4d971f5", "status": "observed"}],
        },
    )
    with open_client(runtime) as client:
        opportunities = client.get("/api/rein/opportunities?limit=600")
        assert opportunities.status_code == 200
        data = opportunities.json()
        snapshot = client.get("/api/rein/status").json()
        assert data["consumer_map"]["available"] is True
        assert data["consumer_map"]["counts"]["capabilities"] == 545
        assert data["consumer_map"]["counts"]["with_observed_consumer"] >= 1
        assert len(data["integration_opportunities"]) >= 3
        capability = next(
            item
            for item in data["items"]
            if item["kind"] == "capability" and item["id"] == "read-only-research-export"
        )
        assert capability["consumer_map"]["available"] is True
        source_id = capability["source_finding_id"]
        assert source_id == "next:read-only-research-export"
        payload = {
            "source_kind": "capability",
            "source_finding_id": source_id,
            "source_snapshot_digest": snapshot["digest"],
            "source_snapshot_observed_at": snapshot["observed_at"],
            "source_snapshot_source": snapshot["source"],
            "repository": capability["repository"],
            "revision": capability["revision"],
            "source_state": capability["status"],
            "category": "INTEGRATE",
            "title": "Bridge Next export",
            "description": "Test action",
            "evidence": ["contract mismatch"],
            "engineering_prompt": "# test prompt",
            "dependencies": [],
            "blockers": [],
            "required_permissions": ["human review"],
            "expected_outcome": "bounded integration",
            "acceptance_criteria": ["a contract test exists"],
            "created_by": "pytest",
        }
        created = client.post("/api/rein/actions", json=payload)
        assert created.status_code == 200, created.text
        assert created.json()["status"] == "completed"
        assert created.json()["action"]["approval"]["approved"] is False
        assert created.json()["action"]["approval"]["dispatchable"] is False
        assert created.json()["action"]["stale"] is True
        assert any(
            "later read-only observation" in reason
            for reason in created.json()["action"]["reasons"]
        )
        duplicate = client.post("/api/rein/actions", json=payload)
        assert duplicate.status_code == 200
        assert duplicate.json()["status"] == "duplicate"
        approved = client.patch(
            f"/api/rein/actions/{created.json()['action_id']}",
            json={"status": "approved", "actor": "pytest", "reason": "should fail"},
        )
        assert approved.status_code == 422


def test_coverage_and_research_endpoints_are_explicit(runtime: RuntimeSettings) -> None:
    with open_client(runtime) as client:
        coverage = client.get("/api/rein/coverage")
        assert coverage.status_code == 200
        data = coverage.json()
        assert data["available"] is True
        assert data["contract"] == "rein-coverage-v1"
        assert data["counts"]["repos_total"] == 43
        assert data["counts"]["assessed"] == 6
        assert data["counts"]["assessed_at_current_revision"] == 0
        assert data["counts"]["independently_verified"] == 0
        assert len(data["rows"]) == 43
        assert sum(data["assessment_blockers"].values()) == 43
        research = client.get("/api/rein/research")
        assert research.status_code == 200
        rdata = research.json()
        assert rdata["total"] == 15
        assert rdata["discovery_total"] == 9
        assert rdata["counts"]["discoveries"] == 9
        assert len(rdata["discoveries"]) == 9
