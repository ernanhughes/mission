"""Render CAC-03-MIGRATION-MATRIX.md from the enriched inventory."""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
INVENTORY = HERE / "CAC-00-INVENTORY.json"
OUT = HERE / "CAC-03-MIGRATION-MATRIX.md"


def main() -> int:
    data = json.loads(INVENTORY.read_text(encoding="utf-8"))
    rows = sorted(data["repositories"], key=lambda r: (r["migration"]["batch"], r["name"]))
    lines = [
        "# CAC-03 — Migration matrix (48 projects)",
        "",
        "**Date:** 2026-12-04 · **Canonical contract:** 0.2.0",
        "",
        "Generated from `CAC-00-INVENTORY.json` (migration fields). Batches 1–2 are delivered; batches 3–4 are planned, not executed. No project outside the pilot/batch scope was modified.",
        "",
        "| Batch | Project | Kind | Current | Target | Mechanism | SDK | Risk | Effort | Eligibility |",
        "|---:|---|---|---:|---:|---|---|---|---|---|",
    ]
    for repo in rows:
        m = repo["migration"]
        lines.append(
            f"| {m['batch']} | {repo['name']} | {repo.get('kind','?')} | {m['current_level']} | {m['target_level']} | "
            f"{m['integration_mechanism']} | {m['sdk_applicability']} | {m['risk']} | {m['migration_effort']} | {m['eligibility']} |"
        )
    lines += [
        "",
        "## Batch definitions",
        "",
        "- **Batch 0 — excluded:** media, books, archives, demos, smoke fixtures and uninspected repos. No CAC participation.",
        "- **Batch 1 — pilots (delivered):** REIN (Python CLI), Worker (TypeScript service), Mission (Python service, Level 1).",
        "- **Batch 2 — second pilots (delivered):** Inspect (capability artifacts), Check (read-only ledger/capability contract).",
        "- **Batch 3 — core apps (planned):** Writer, Workbench, ALIVE, Next, Reader, Sidecar, Praxis.",
        "- **Batch 4 — remaining eligible (planned):** libraries, experiments and dependent tools; static manifests where no runtime surface exists.",
        "",
        "## Effort key",
        "",
        "`S` = manifest + thin adapter (hours) · `M` = provider/interface work (days) · `L` = new native surface or contract change (not proposed here).",
        "",
        "## Exclusions with reason",
        "",
    ]
    for repo in rows:
        m = repo["migration"]
        if m["batch"] == 0:
            lines.append(f"- `{repo['name']}` — {m['exclusion_reason']}.")
    lines += [
        "",
        "## Rules",
        "",
        "- Do not modify business logic to satisfy a catalogue requirement.",
        "- Dirty worktrees are preserved; only new files are added.",
        "- A static manifest never claims operational health.",
        "- Level 3–5 requires separate authorization; this matrix is a plan, not an approval.",
        "",
    ]
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("wrote", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
