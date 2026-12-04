# CAC-03 — Migration matrix (48 projects)

**Date:** 2026-12-04 · **Canonical contract:** 0.2.0

Generated from `CAC-00-INVENTORY.json` (migration fields). Batches 1–2 are delivered; batches 3–4 are planned, not executed. No project outside the pilot/batch scope was modified.

| Batch | Project | Kind | Current | Target | Mechanism | SDK | Risk | Effort | Eligibility |
|---:|---|---|---:|---:|---|---|---|---|---|
| 0 | fine-tuning | book | 0 | 0 | excluded | n/a | low | S | ineligible |
| 0 | hugo-bookkit | library | 0 | 0 | excluded | n/a | low | S | ineligible |
| 0 | inspect-worktrees | unknown | 0 | 0 | excluded | n/a | low | S | defer |
| 0 | mission-backup-20261123-095604 | archive | 0 | 0 | excluded | n/a | low | S | ineligible |
| 0 | movies | media | 0 | 0 | excluded | n/a | low | S | ineligible |
| 0 | music | media | 0 | 0 | excluded | n/a | low | S | ineligible |
| 0 | pi-agents | unknown | 0 | 0 | excluded | n/a | low | S | defer |
| 0 | possibility | experiment | 0 | 0 | excluded | n/a | low | S | defer |
| 0 | workbench-ar06-service | archive | 0 | 0 | excluded | n/a | low | S | ineligible |
| 0 | worker-smoke | experiment | 0 | 0 | excluded | n/a | low | S | ineligible |
| 0 | youtube-videos | media | 0 | 0 | excluded | n/a | low | S | ineligible |
| 0 | zeromodel-demos | library | 0 | 0 | excluded | n/a | low | S | ineligible |
| 1 | mission | service | 1 | 2 | native | python | low | S | eligible |
| 1 | rein | cli | 2 | 3 | native | python | low | S | eligible |
| 1 | worker | service | 2 | 3 | native | typescript | low | S | eligible |
| 2 | check | cli | 2 | 3 | native | python | medium | S | eligible |
| 2 | inspect | cli | 2 | 3 | native | python | low | S | eligible |
| 3 | alive | service | 2 | 3 | native | python | medium | M | eligible |
| 3 | next | cli | 2 | 3 | wrapper | python | medium | M | eligible |
| 3 | praxis | service | 2 | 3 | native | python | medium | M | eligible |
| 3 | reader | service | 2 | 3 | native | python | medium | M | eligible |
| 3 | sidecar | cli | 2 | 3 | native | python | medium | M | eligible |
| 3 | workbench | service | 2 | 3 | native | python | medium | M | eligible |
| 3 | writer | service | 2 | 3 | native | python | medium | M | eligible |
| 4 | ai | library | 1 | 1 | static | static | low | M | eligible |
| 4 | aitest | library | 1 | 1 | static | static | low | M | eligible |
| 4 | bookbuilder | cli | 1 | 2 | wrapper | python | low | M | eligible |
| 4 | capsule | cli | 1 | 2 | wrapper | python | low | M | eligible |
| 4 | clearport | service | 1 | 2 | wrapper | python | low | M | eligible |
| 4 | clipper-ai | cli | 1 | 2 | wrapper | python | low | M | eligible |
| 4 | cocoder | cli | 1 | 2 | wrapper | python | low | M | eligible |
| 4 | codeai | library | 1 | 1 | static | static | low | M | eligible |
| 4 | cortex | library | 1 | 1 | static | static | low | M | eligible |
| 4 | dynamic | library | 1 | 1 | static | static | low | M | eligible |
| 4 | evidence-repair | cli | 1 | 2 | wrapper | python | low | M | eligible |
| 4 | improve | cli | 1 | 2 | wrapper | python | low | M | eligible |
| 4 | llm-capture | cli | 1 | 2 | wrapper | python | low | M | eligible |
| 4 | progress | cli | 1 | 2 | wrapper | python | low | M | eligible |
| 4 | smarter | library | 0 | 1 | static | static | low | M | eligible |
| 4 | spec-gap-experiment | experiment | 0 | 1 | static | static | low | M | eligible |
| 4 | stephanie | service | 1 | 2 | wrapper | python | low | M | eligible |
| 4 | steward | cli | 1 | 2 | wrapper | python | low | M | eligible |
| 4 | tmy | service | 2 | 2 | wrapper | python | low | M | eligible |
| 4 | translator | cli | 1 | 2 | wrapper | python | low | M | eligible |
| 4 | verity | library | 1 | 1 | static | static | low | M | eligible |
| 4 | video | cli | 1 | 2 | wrapper | python | low | M | eligible |
| 4 | work | cli | 1 | 2 | wrapper | python | low | M | eligible |
| 4 | zeromodel | library | 1 | 1 | static | static | low | M | eligible |

## Batch definitions

- **Batch 0 — excluded:** media, books, archives, demos, smoke fixtures and uninspected repos. No CAC participation.
- **Batch 1 — pilots (delivered):** REIN (Python CLI), Worker (TypeScript service), Mission (Python service, Level 1).
- **Batch 2 — second pilots (delivered):** Inspect (capability artifacts), Check (read-only ledger/capability contract).
- **Batch 3 — core apps (planned):** Writer, Workbench, ALIVE, Next, Reader, Sidecar, Praxis.
- **Batch 4 — remaining eligible (planned):** libraries, experiments and dependent tools; static manifests where no runtime surface exists.

## Effort key

`S` = manifest + thin adapter (hours) · `M` = provider/interface work (days) · `L` = new native surface or contract change (not proposed here).

## Exclusions with reason

- `fine-tuning` — no application surface (media/book/archive/demo/fixture).
- `hugo-bookkit` — no application surface (media/book/archive/demo/fixture).
- `inspect-worktrees` — uninspected.
- `mission-backup-20261123-095604` — no application surface (media/book/archive/demo/fixture).
- `movies` — no application surface (media/book/archive/demo/fixture).
- `music` — no application surface (media/book/archive/demo/fixture).
- `pi-agents` — uninspected.
- `possibility` — uninspected.
- `workbench-ar06-service` — no application surface (media/book/archive/demo/fixture).
- `worker-smoke` — no application surface (media/book/archive/demo/fixture).
- `youtube-videos` — no application surface (media/book/archive/demo/fixture).
- `zeromodel-demos` — no application surface (media/book/archive/demo/fixture).

## Rules

- Do not modify business logic to satisfy a catalogue requirement.
- Dirty worktrees are preserved; only new files are added.
- A static manifest never claims operational health.
- Level 3–5 requires separate authorization; this matrix is a plan, not an approval.
