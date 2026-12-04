import csv
import json
from pathlib import Path

base = Path("docs/acceptance/REIN-UI-03")
cov = json.load(open(base / "final-coverage.json", encoding="utf-8"))
live = json.load(open(base / "live-coverage.json", encoding="utf-8"))
queue = json.load(open(base / "final-queue.json", encoding="utf-8"))
opps = json.load(open(base / "final-opportunities.json", encoding="utf-8"))
res = json.load(open(base / "final-research.json", encoding="utf-8"))
actions = json.load(open(base / "final-actions.json", encoding="utf-8"))
refresh = json.load(open(base / "final-refresh.json", encoding="utf-8"))
dispatch = json.load(open(base / "final-dispatch.json", encoding="utf-8"))
status = json.load(open(base / "final-status.json", encoding="utf-8"))

accept = {
    "commission": "REIN-UI-03",
    "date": "2026-12-04",
    "live_app": "http://127.0.0.1:8790/rein",
    "health": {"status": "ok", "schema_version": 55},
    "assessment_snapshot": {
        "observed_at": status.get("observed_at"),
        "digest": status.get("digest"),
        "source": status.get("source"),
    },
    "coverage": {
        "before_commission": {
            "observed": 6,
            "repos_total": 43,
            "basis": "baseline-refresh.json / REIN-UI-02 latest success 2026-12-03",
        },
        "after_first_authorised_refresh": live["after"]["counts"],
        "after_first_refresh_before": live["before"]["counts"],
        "final": cov["counts"],
        "final_blockers": cov["assessment_blockers"],
        "final_observation_blockers": cov["observation_blockers"],
    },
    "consumer_map": {
        "counts": opps["consumer_map"]["counts"],
        "observed_consumers": opps["consumer_map"]["counts"]["observed_consumer_edges"],
        "capabilities_with_observed_consumer": opps["consumer_map"]["counts"]["with_observed_consumer"],
        "capabilities_with_no_observed_consumer": opps["consumer_map"]["counts"]["no_observed_consumer"],
        "integration_opportunities": len(opps["integration_opportunities"]),
        "integration_ids": [o["id"] for o in opps["integration_opportunities"]],
    },
    "research": {
        "outcomes": res["counts"]["outcomes"],
        "discoveries": res["counts"]["discoveries"],
        "dispositions": res["counts"]["dispositions"],
        "discovery_states": res["counts"]["discovery_states"],
        "independent_verification_blocked": res["counts"]["with_independent_verification_blocked"],
    },
    "queue": {
        "total": queue["counts"]["total"],
        "buckets": queue["counts"]["buckets"],
        "coverage_gaps": queue["counts"]["coverage_gaps"],
        "capability_integration_items": queue["counts"]["capability_integration_items"],
        "blocked_workflows": queue["counts"]["blocked_workflows"],
        "confirmed_defects": queue["counts"]["confirmed_defects"],
        "stale": queue["counts"]["stale"],
        "negative_results": queue["counts"]["negative_results"],
    },
    "refresh": {
        "latest_success_status": refresh["latest_success"]["status"],
        "observed_at": refresh["latest_success"]["observed_at"],
        "coverage": refresh["latest_success"]["coverage"],
        "assessment_unchanged": refresh["assessment"]["observed_at"],
        "assessment_digest": refresh["assessment"]["digest"],
    },
    "actions": {
        "preserved_existing": {
            "id": "rein-action-4958b1cea2ee5aab",
            "status": "pending",
            "source_kind": "portfolio",
            "source_finding_id": "next",
            "stale": True,
            "approved": False,
            "dispatchable": False,
        },
        "new_capability_action": {
            "id": "rein-action-237d60a5dedd9957",
            "status": "pending",
            "source_kind": "capability",
            "source_finding_id": "next:read-only-research-export",
            "stale": True,
            "approved": False,
            "dispatchable": False,
        },
        "persisted_after_restart": True,
        "duplicate_detection": True,
        "approval_attempt_rejected_http": 422,
    },
    "dispatch": {
        "status": dispatch["status"],
        "dispatch_available": dispatch["dispatch_available"],
        "qualified_dispatch_routes": dispatch["qualified_dispatch_routes"],
        "reason": dispatch["reason_text"],
    },
    "tests": {},
    "limitations": [
        "Observed coverage is 43/43, but only 6/43 have deep assessments and zero are at the current revision; zero independently verified.",
        "The consumer map is static and bounded; absence of an observed consumer is not proof that none exists.",
        "Nine discovery rows come from actual research-outcome JSONL rows; any additional Next frontier discoveries are not exposed by the current export.",
        "No dispatch or execution route exists; pending is not approval.",
    ],
}
accept["tests"] = {
    "focused_backend": {
        "command": ".venv\\Scripts\\python.exe -m pytest backend/tests/test_rein_operational.py backend/tests/test_rein_ui03.py backend/tests/test_migrations_and_seed.py -q",
        "result": "19 passed, 1 warning",
        "log": "focused-backend-tests.log",
    },
    "focused_frontend": {
        "command": "npx vitest run src/test/ReinPage.test.tsx src/test/ReinOperational.test.tsx",
        "result": "2 files passed; 23/23 tests passed",
        "log": "focused-frontend-tests.log",
    },
    "production_build": {
        "command": "npm run build",
        "result": "success; built in 936 ms; only the pre-existing chunk-size warning",
        "log": "final-build.log",
    },
    "full_frontend": {
        "command": "npm test -- --reporter=dot",
        "result": "4 failed files / 37 passed files; 8 failed / 255 passed tests",
        "failed_files": [
            "src/test/InspectPage.test.tsx",
            "src/test/LivingBookPage.test.tsx",
            "src/test/Publishing.test.tsx",
            "src/test/StephaniePanel.test.tsx",
        ],
        "diagnosis": "InspectPage and LivingBookPage pass 10/10 in isolation; Publishing and StephaniePanel reproduce 6 failures in isolation and are pre-existing (Stephanie expects port 8766, current code posts to 8767). None are REIN files.",
        "log": "full-frontend-tests.log",
    },
    "isolated_inspect_livingbook": {
        "command": "npx vitest run src/test/InspectPage.test.tsx src/test/LivingBookPage.test.tsx",
        "result": "2 files passed; 10/10 tests passed",
        "log": "isolated-inspect-livingbook.log",
    },
    "pre_existing_publishing_stephanie": {
        "command": "npx vitest run src/test/Publishing.test.tsx src/test/StephaniePanel.test.tsx",
        "result": "2 files failed; 6 failed / 9 passed tests",
        "log": "pre-existing-publishing-stephanie.log",
    },
}

(base / "ACCEPTANCE.json").write_text(json.dumps(accept, indent=2) + "\n", encoding="utf-8")
with open(base / "coverage-matrix.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(
        [
            "repo",
            "verdict",
            "depth",
            "snapshot_head",
            "current_head",
            "observed",
            "assessed",
            "assessed_at_current_revision",
            "independently_verified",
            "primary_blocker",
            "assessment_blocker",
            "observation_blocker",
        ]
    )
    for row in cov["matrix"]:
        writer.writerow(
            [
                row["repo"],
                row["verdict"],
                row["depth"],
                row["snapshot_head"],
                row["current_head"],
                row["observed"],
                row["assessed"],
                row["assessed_at_current_revision"],
                row["independently_verified"],
                row["primary_blocker"],
                row["assessment_blocker"],
                row["observation_blocker"],
            ]
        )
print(
    "wrote",
    len(accept["consumer_map"]["integration_ids"]),
    "opportunities;",
    accept["research"]["discoveries"],
    "discoveries",
)
