# CAC-00-GAP-MATRIX — Per-repository gap analysis against the Cultivation Application Contract

**Inventory date:** 2026-12-04
**Purpose:** For each repository, state the current CAC participation level, what is missing to reach the next level, and the recommended migration style (native / wrapper / external read-only / static only / excluded). Source observation is not runtime proof.

## Participation levels (from commission)

| Level | Meaning |
|---|---|
| 0 — Discovered | Mission knows the project exists |
| 1 — Described | Purpose, responsibilities and capabilities declared |
| 2 — Observable | Health, readiness, activity and problems inspectable |
| 3 — Callable | Harness can invoke qualified read-only operations |
| 4 — Governed actor | Authorised, auditable operations with controlled side effects |
| 5 — Cultivable | System can evaluate outcomes, retain learning, propose improvements |

Initial target: move every **eligible active** application to Level 2. Then selectively move important applications through Levels 3–5. Retired/test-only repositories may remain Tier 0.

## Gap matrix by repository

| # | Repository | Claimed level | Gap to Level 2 (observable) | Gap to Level 3 (callable read-only) | Recommended style | Notes |
|---|---|---|---|---|---|---|
| 1 | mission | 1 | Add `cultivation-app.json`; expose read-only `/api/cac/describe` (or project-understanding projection) with source/time/revision/expiry | Read-only operations already gated behind HARNESS preflight; no new public port | native | Dirty R1 tree — do not touch existing files; new `cultivation-app.json` only |
| 2 | worker | 2 | None (health endpoint source-proven) | Expose `GET /cac/capabilities` + read-only describe surface on existing port | wrapper or native | `/health` already exists; no new port |
| 3 | writer | 2 | None (CLI + web contract source-proven) | Read-only editorial/metadata operations via existing API | native | Fingerprint-based staleness already provides freshness |
| 4 | workbench | 2 | None (contract source-proven) | Read-only editing/decisions surface via existing API | native | Author pairing disabled — governed write surface stays blocked |
| 5 | alive | 2 | None (event contract + API source-proven) | Read-only workspace/source query via existing ALIVE APIs | native | Do not replace ALIVE envelope |
| 6 | check | 2 | None (CLI + Mission read-only ledger) | Read-only findings/repairs export via existing CLI | wrapper | Check remains sole ledger writer |
| 7 | rein | 2 | None (read-only CLI chain source-proven) | Read-only inventory/scan/qualify operations via CLI | native | Pilot; ideal read-only candidate |
| 8 | inspect | 2 | None (capability schema source-proven) | Read-only `inspect.py` operations | native | Already emits `capabilities.json` — close to CAC capabilities surface |
| 9 | next | 2 | None (export contract source-proven) | Read-only `next export` via CLI | wrapper | Launch blocked in Mission pending contract review |
| 10 | bookbuilder | 1 | Add `cultivation-app.json` (purpose, capabilities, entrypoints); no health surface exists (batch CLI) | Read-only `bookbuilder build --config` dry-run | static only | Publishing artifacts can be overwritten — no build action enabled by default |
| 11 | cocoder | 1 | Add `cultivation-app.json`; health/status surface | Read-only `cocoder review --format json` | wrapper | Requires configured review artifact |
| 12 | cortex | 1 | Add `cultivation-app.json`; `runtime health` is the health surface | Read-only `cortex runtime list` / plugin list | static only | Foundation slice only |
| 13 | dynamic | 1 | Add `cultivation-app.json`; no health surface | Read-only capability qualification via test suite | static only | Engineering qualification only |
| 14 | evidence-repair | 1 | Add `cultivation-app.json`; no health surface | Read-only deterministic planner | static only | Day-one scope |
| 15 | reader | 2 | None (REST contract source-proven) | Read-only narration/job query via API | native | Maintenance mode; mock adapter for tests |
| 16 | video | 1 | Add `cultivation-app.json`; no health surface | Read-only `video create` deterministic planner | static only | Model-mediated revision not yet added |
| 17 | work | 1 | Add `cultivation-app.json`; verified read-only opportunity export not configured | Read-only `work opportunities --json` | wrapper | Blocked in Mission until export contract reviewed; PostgreSQL required |
| 18 | zeromodel | 1 | Add `cultivation-app.json`; no health surface | Read-only artifact query | static only | Library; bounded claims |
| 19 | zeromodel-demos | 0 | — | — | excluded | Demo companion |
| 20 | praxis | 2 | None (MCP adapter + Worker workflow source-proven) | Read-only strategy/outcome query via MCP | native | Single-task qualification; not general superiority |
| 21 | sidecar | 2 | None (read-only observation contract source-proven) | Read-only observation/query via plugins | native | Read-only by design; must not mutate context |
| 22 | worker-smoke | 0 | — | — | excluded | Smoke fixture; preserve untracked file |
| 23 | capsule | 1 | Add `cultivation-app.json`; no health surface | Read-only `capsule repo <name> status` | static only | Depends on `C:\Projects\ai` |
| 24 | clearport | 1 | Add `cultivation-app.json`; API source-proven but not launched | Read-only GET /v1/overview | static only | External Salesforce dependency; not part of core harness loop |
| 25 | clipper-ai | 1 | Add `cultivation-app.json`; no health surface | Read-only CLI generation (external webui_forge) | static only | External model backend |
| 26 | codeai | 1 | Add `cultivation-app.json`; no health surface | Read-only ledger/query | static only | Foundation slice |
| 27 | llm-capture | 1 | Add `cultivation-app.json`; no health surface | Read-only capture records | static only | Security-sensitive TLS tool; not part of harness loop |
| 28 | progress | 1 | Add `cultivation-app.json`; DB unconfigured (url empty) | Read-only import/query | static only | Personal evidence manager; database unconfigured |
| 29 | steward | 1 | Add `cultivation-app.json`; no health surface | Read-only evidence report | static only | Control plane, not intelligence layer |
| 30 | translator | 1 | Add `cultivation-app.json`; depends on running Worker | Read-only translation query via Worker | wrapper | Requires Worker running; dependent application |
| 31 | verity | 1 | Add `cultivation-app.json`; no health surface | Read-only capsule/target query | static only | Verification/gating system |
| 32 | ai | 1 | Add `cultivation-app.json`; library, no service surface | Read-only library query | static only | Shared library; Writer-independent |
| 33 | stephanie | 1 | Add `cultivation-app.json`; no stable HTTP contract source-proven | Read-only pipeline query once HTTP contract verified | wrapper | Feature branch; verify HTTP contract first |
| 34 | fine-tuning | 0 | — | — | excluded | Book manuscript; no application surface |
| 35 | hugo-bookkit | 0 | — | — | excluded | Library module; no application surface |
| 36 | movies | 0 | — | — | excluded | Media |
| 37 | music | 0 | — | — | excluded | Media |
| 38 | youtube-videos | 0 | — | — | excluded | Media |
| 39 | mission-backup-20261123-095604 | 0 | — | — | excluded | Dated archive backup |
| 40 | pi-agents | 0 | Needs source inspection | — | TBD | Uninspected |
| 41 | possibility | 0 | Needs source inspection | — | TBD | Uninspected |
| 42 | inspect-worktrees | 0 | Needs source inspection | — | TBD | Uninspected |

## Recommended migration styles

- **native:** Application adds `cultivation-app.json` and (where it already has one) a read-only status surface on its existing entrypoint. Best for mission, worker, writer, workbench, alive, check, rein, inspect, reader, praxis, sidecar, next.
- **wrapper:** A thin external adapter exposes CAC fields without changing the application. Best for translator (depends on Worker), work (export not verified), cocoder (needs review artifact), stephanie (HTTP contract unverified).
- **external read-only:** Harness observes via CLI export or database read-only session without launching. Best for next, check, bookbuilder (dry-run).
- **static only:** A `cultivation-app.json` manifest with declared purpose/capabilities; no live status surface. Best for libraries, experiments, tools: bookbuilder, cortex, dynamic, evidence-repair, video, zeromodel, capsule, clearport, clipper-ai, codeai, llm-capture, progress, steward, verity, ai, stephanie (pending).
- **excluded:** Media, books, archives, demos, smoke fixtures, uninspected repos: fine-tuning, hugo-bookkit, zeromodel-demos, movies, music, youtube-videos, mission-backup, worker-smoke, pi-agents, possibility, inspect-worktrees.

## Dirty-worktree constraints

- `mission`: pre-existing HARNESS-02A-R1 documentation (8 entries) must be preserved. Only add new files (e.g. `cultivation-app.json`); do not modify any existing dirty file.
- `rein`, `inspect`, `worker-smoke`: untracked new files preserved; do not stage or commit.

## Level-3+ gating (separate decision)

Levels 3–5 (callable, governed actor, cultivable) are **not authorized** by this commission. Phase 4 is a separate owner decision. No new public port, no uncontrolled daemon, no inference, no canonical source mutation, no HARNESS-02B.
