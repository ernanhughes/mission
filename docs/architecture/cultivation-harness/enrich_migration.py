"""Enrich CAC-00-INVENTORY.json with CAC-03 migration fields (read-only source, writes the inventory)."""
from __future__ import annotations

import json
from pathlib import Path

INVENTORY = Path(r"C:\Projects\mission\docs\architecture\cultivation-harness\CAC-00-INVENTORY.json")

BATCH_1 = {"rein", "worker", "mission"}
BATCH_2 = {"inspect", "check"}
BATCH_3 = {"writer", "workbench", "alive", "next", "reader", "sidecar", "praxis"}
BATCH_4 = {
    "bookbuilder", "cocoder", "cortex", "dynamic", "evidence-repair", "video", "work",
    "zeromodel", "capsule", "clearport", "clipper-ai", "codeai", "llm-capture", "progress",
    "steward", "translator", "verity", "ai", "aitest", "stephanie",
}
BATCH_0 = {
    "fine-tuning", "hugo-bookkit", "zeromodel-demos", "worker-smoke", "movies", "music",
    "youtube-videos", "mission-backup-20261123-095604", "workbench-ar06-service",
    "pi-agents", "possibility", "inspect-worktrees",
}


def migration_for(repo: dict) -> dict:
    name = repo["name"]
    level = repo.get("cac_level_claim", 0)
    kind = repo.get("kind")
    if name in BATCH_0:
        uninspected = name in {"pi-agents", "possibility", "inspect-worktrees"}
        return {
            "batch": 0,
            "eligibility": "defer" if uninspected else "ineligible",
            "current_level": level,
            "target_level": 0,
            "integration_mechanism": "excluded",
            "sdk_applicability": "n/a",
            "existing_integration": "none source-proven",
            "dependencies": [],
            "risk": "low",
            "migration_effort": "S",
            "exclusion_reason": "uninspected" if uninspected else "no application surface (media/book/archive/demo/fixture)",
        }
    if name in BATCH_1:
        return {
            "batch": 1,
            "eligibility": "eligible",
            "current_level": level,
            "target_level": 3 if name in {"rein", "worker"} else 2,
            "integration_mechanism": "native",
            "sdk_applicability": "typescript" if name == "worker" else "python",
            "existing_integration": "own CLI/HTTP surface; ALIVE link for mission",
            "dependencies": ["git"] if name == "rein" else (["postgresql"] if name == "mission" else ["bun"]),
            "risk": "low",
            "migration_effort": "S",
            "exclusion_reason": None,
        }
    if name in BATCH_2:
        return {
            "batch": 2,
            "eligibility": "eligible",
            "current_level": level,
            "target_level": 3,
            "integration_mechanism": "native",
            "sdk_applicability": "python",
            "existing_integration": "capability artifacts / read-only ledger",
            "dependencies": ["jsonschema", "pi"] if name == "inspect" else ["postgresql"],
            "risk": "low" if name == "inspect" else "medium",
            "migration_effort": "S",
            "exclusion_reason": None,
        }
    if name in BATCH_3:
        return {
            "batch": 3,
            "eligibility": "eligible",
            "current_level": level,
            "target_level": 3,
            "integration_mechanism": "wrapper" if name in {"next", "work"} else "native",
            "sdk_applicability": "python",
            "existing_integration": "existing CLI/HTTP surface",
            "dependencies": ["postgresql"] if name in {"writer", "work"} else [],
            "risk": "medium",
            "migration_effort": "M",
            "exclusion_reason": None,
        }
    # batch 4
    mechanism = "static" if kind in {"library", "experiment", "book", "script", "tool"} else "wrapper"
    return {
        "batch": 4,
        "eligibility": "eligible",
        "current_level": level,
        "target_level": 2 if mechanism != "static" else 1,
        "integration_mechanism": mechanism,
        "sdk_applicability": "python" if mechanism == "wrapper" else "static",
        "existing_integration": "existing CLI/library surface",
        "dependencies": [],
        "risk": "low",
        "migration_effort": "M",
        "exclusion_reason": None,
    }


def main() -> int:
    data = json.loads(INVENTORY.read_text(encoding="utf-8"))
    for repo in data["repositories"]:
        repo["migration"] = migration_for(repo)
    data["migration_summary"] = {
        "canonical_contract": "0.2.0",
        "batch_0_excluded": len([r for r in data["repositories"] if r["migration"]["batch"] == 0]),
        "batch_1_pilots": len([r for r in data["repositories"] if r["migration"]["batch"] == 1]),
        "batch_2_inspect_check": len([r for r in data["repositories"] if r["migration"]["batch"] == 2]),
        "batch_3_core_apps": len([r for r in data["repositories"] if r["migration"]["batch"] == 3]),
        "batch_4_remaining": len([r for r in data["repositories"] if r["migration"]["batch"] == 4]),
        "note": "Batches 1-2 manifests and adapters are delivered; batch 3-4 are planned, not executed.",
    }
    INVENTORY.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print("updated", INVENTORY)
    print(data["migration_summary"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
