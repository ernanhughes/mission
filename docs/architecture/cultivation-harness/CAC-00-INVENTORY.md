# CAC-00-INVENTORY — Cultivation Application Contract Ecosystem Inventory

**Inventory date:** 2026-12-04
**Scope:** `C:\Projects` immediate subdirectories (read-only discovery)
**Machine-readable ledger:** `CAC-00-INVENTORY.json` (same folder)
**Method:** Directory enumeration + `git status --porcelain --untracked-files=all` + README / pyproject.toml / package.json inspection. No source modified, no services started, no commits or pushes. Dirty worktrees preserved.

## 1. What was discovered

`C:\Projects` contains **48 directories** (plus `models.txt` and `desktop.ini`), all of which appear to be application, library, book, experiment, media or archive material. 44 have obtainable git status; 4 could not be inspected at root level (no README and/or no `.git` at root): `pi-agents`, `inspect-worktrees`, `mission-backup-20261123-095604` and `workbench-ar06-service`. `possibility` has a git status but its README contains only a heading.

| Category | Count | Examples |
|---|---:|---|
| active service | 25 | mission, worker, writer, workbench, alive, check, rein, inspect, next, reader, work, tmy, translator, sidecar, praxis, capsule, clearport, progress, steward, verity, bookbuilder, cocoder, improve, video, stephanie |
| library | 5 | cortex, hugo-bookkit, zeromodel, ai, aitest |
| experiment | 8 | dynamic, evidence-repair, zeromodel-demos, worker-smoke, codeai, possibility, smarter, spec-gap-experiment |
| book | 1 | fine-tuning |
| media | 3 | movies, music, youtube-videos |
| archive | 2 | workbench-ar06-service, mission-backup-20261123-095604 |
| script | 1 | clipper-ai |
| tool | 1 | llm-capture |
| unknown / uninspected | 2 | pi-agents, inspect-worktrees |

## 2. Dirty worktrees (preserved, not touched)

| Repository | Branch / HEAD | Dirty entries | Handling |
|---|---|---|---|
| mission | main / 0603f34 | 8 entries: 7 modified + 1 untracked, all under `docs/architecture/cultivation-harness/` (HARNESS-02A-R1 status, handoff, register, README, source registry, new doc 48) | **Preserved.** No file in this set was read for modification; all are pre-existing R1 documentation work. |
| rein | main / 0d37eab | 1 untracked: `scripts/readonly_refresh.py` | Preserved (new inspection-script work). |
| inspect | main / b880993 | 2 untracked: `docs/consumer-map-contract.md`, `scripts/build_consumer_map.py` | Preserved (new inspection-contract work). |
| worker-smoke | master / ccde888 | 1 untracked: `c06-w1c-20261130015357/answer.txt` | Preserved (smoke fixture output). |
| stephanie | codex/ar06-loop-live-qualification / 1a07a8ec | clean (feature branch) | Preserved; on a feature branch, not main. |

All other inspected repositories are clean on `main` (or `master` for worker-smoke/spec-gap-experiment).

## 3. Per-repository inventory (summary)

Full machine-readable detail (purpose authority, entrypoints, health endpoint, test command, data owner, event behaviour, git state, capability classification, CAC level claim) is in `CAC-00-INVENTORY.json`.

### Core harness applications (first-class coordination / execution layer)

| Repo | Kind | Purpose (one line) | Health surface | Git state | CAC level claim |
|---|---|---|---|---|---|
| mission | service (Python/TS) | Ecosystem control centre: registry, discovery, workspaces, Writer/Check/ALIVE integrations | `GET /api/health` (source-proven) | DIRTY (preserve) | 1 — declared |
| worker | service (Bun/TS) | Work gateway to OpenCode runtime; `POST /v1/work`, route/resource accounting | `GET /health` on 127.0.0.1:7317 (source-proven, not live-probed) | clean | 2 — observed |
| writer | service (Python) | Editorial/readability reports, findings, locators, immutable receipt store | writer-web port 8010; CLI `runtime.info` (source-proven) | clean | 2 — observed |
| workbench | service (Python) | Chat book editing, proposals, checks, auditable commits, Writer deep links | FastAPI on 127.0.0.1 (source-proven, not launched) | clean | 2 — observed |
| alive | service (Python/Node) | Persistent AI workspace, event bus, workspaces, sources, experience | ALIVE backend API (source-proven; default loopback per Mission docs) | clean | 2 — observed |
| check | cli (Python) | Engineering review + repair, PostgreSQL ledger, sole repair-state writer | `check status` CLI (source-proven; no HTTP) | clean | 2 — observed |
| rein | cli (Python) | Integrity investigation harness; read-only by design | CLI exit codes (0/2/3); no HTTP | 1 untracked (preserve) | 2 — observed |
| inspect | cli (Python) | Pi-powered repo capability inspector; `capabilities.json` artifact | None (batch CLI) | 2 untracked (preserve) | 2 — observed |
| next | cli (Python) | Research discovery engine; opportunities, versioned read-only export | Local SQLite / `NEXT_DSN` read-only (source-proven) | clean | 2 — observed |

### Supporting / dependent applications

| Repo | Kind | Purpose | Health surface | Git state | CAC level claim |
|---|---|---|---|---|---|
| bookbuilder | cli | EPUB/PDF via Pandoc; Hugo book starter | None (batch CLI) | clean | 1 — declared |
| cocoder | cli | Evidence-backed code review; JSON review schema | None (no persistent HTTP) | clean | 1 — declared |
| cortex | library | Plugin-based cognitive runtime | `cortex runtime health` (source-proven) | clean | 1 — declared |
| dynamic | library | Capability/runtime, verification, experience store | None | clean | 1 — declared |
| evidence-repair | cli | DSPy repo-repair experiment | None | clean | 1 — declared |
| reader | service | TTS voice/audio engine, Qwen3-TTS, maintenance mode | `POST /v1/narrations` on 127.0.0.1:8001 (source-proven, not launched) | clean | 2 — observed |
| video | cli | Programmable video studio; Remotion + FFmpeg | None | clean | 1 — declared |
| work | cli | Commercial opportunity engine; PostgreSQL | Local web dashboard port 8765 (source-proven, not launched) | clean | 1 — declared |
| zeromodel | library | Visual AI computing artifacts | None | clean | 1 — declared |
| praxis | service | Effectiveness engine; MCP adapter to OpenCode; Worker workflow | None source-proven (MCP stdio) | clean | 2 — observed |
| sidecar | cli | Read-only session observer; ZeroMQ plugins | None | clean | 2 — observed |
| capsule | cli | Immutable evidence-package compiler; PostgreSQL history | None | clean | 1 — declared |
| clearport | service | Read-only Salesforce client portal; Auth0 | FastAPI API (source-proven, not launched) | clean | 1 — declared |
| clipper-ai | cli | Batch image generation via webui_forge | None | clean | 1 — declared |
| codeai | library | Durable epistemic runtime for heterogeneous AI | None | clean | 1 — declared |
| llm-capture | tool | Local allowlisted LLM traffic capture (mitmproxy, 127.0.0.1) | None | clean | 1 — declared |
| progress | cli | Life-evidence importer/viewer; day-oriented | None | clean | 1 — declared |
| steward | cli | Control plane for AI work across Git repos | None | clean | 1 — declared |
| translator | cli (Node) | Book translation via Worker HTTP | Depends on Worker /health | clean | 1 — declared |
| verity | library | Context capsules → auditable gated targets | None | clean | 1 — declared |
| ai | library | Shared embeddings/retrieval/memory/inference | None | clean | 1 — declared |
| stephanie | service | Self-evolving research assistant (DSPy, Ollama, pgvector) | No stable HTTP contract source-proven | feature branch | 1 — declared |

### Books / media / archive (no application surface)

| Repo | Kind | Handling |
|---|---|---|
| fine-tuning | book (48-chapter manuscript, drafts) | Static-only / excluded; manuscript canonical, no publication authorized here |
| hugo-bookkit | library (Hugo module) | Static manifest or excluded; consumed by book sites under `C:\books` |
| zeromodel-demos | experiment (demos) | Static manifest or excluded |
| worker-smoke | experiment (smoke fixture) | Tier 0 / excluded; preserve untracked answer file |
| movies / music / youtube-videos | media | Excluded; no application surface |
| mission-backup-20261123-095604 | archive (dated backup) | Excluded unless verified |
| pi-agents / possibility / inspect-worktrees | unknown | Needs source inspection before categorization |

## 4. Capability classification notes

Per the commission, capabilities are classified as **implemented**, **source-only**, **operationally observed**, **synthetic-qualified**, **blocked**, **inferred** or **unknown**. Source observation is not treated as runtime proof.

- **Implemented + observed:** worker (`/health` source-proven), writer (editorial API source-proven), workbench (contract source-proven), alive (event contract source-proven), check (CLI + Mission read-only ledger), rein (read-only CLI chain), inspect (capability schema source-proven), next (export contract source-proven), reader (REST contract source-proven), praxis (MCP adapter + Worker workflow source-proven), sidecar (read-only observation contract).
- **Implemented + source-only only:** bookbuilder, cocoder, cortex, dynamic, evidence-repair, video, clearport, clipper-ai, codeai, llm-capture, progress, steward, translator, verity, ai, capsule, stephanie — contract shape exists in source but no live health/status was probed during this read-only inventory.
- **No application surface:** fine-tuning, hugo-bookkit, zeromodel-demos, movies, music, youtube-videos, mission-backup.
- **Unknown:** pi-agents, possibility, inspect-worktrees.

## 5. Cross-references to existing Mission registers

- Mission's existing project register tracks `mission`, `worker`, `harness` profiles via `mission.harness-project-understanding.v1` (three-project projection; book purpose confirmed by programme owner 2026-12-04, revision 1.0.0).
- MC01-INVENTORY.md (23 Oct 2026) previously classified 98 directory candidates across `C:\Projects` and `C:\books`; this CAC-00 inventory re-scans only `C:\Projects` immediate subdirectories and is reconciled against MC01 in `CAC-00-CONTRACT-RECONCILIATION.md`.
- MC-CULTIVATION-APPS-01.md describes the existing `cultivation_applications` / `cultivation_app_repos` tables and GitHub-sourced inventory; the CAC manifest is additive to (not a replacement for) Mission's application registry.
- ALIVE event fabric (`event_type` payloads: STARTED, PREPARED, FINISHED, REQUESTED, SELECTED, LINK, ATTACHED, SAVED, DELETED) is the existing cooperation mechanism; CAC `events` fields map onto it without replacing the ALIVE envelope.
- Worker's versioned contracts (`worker.work-request.v1`, `worker.work-result.v1`, `/health`, Context Viewer `context-viewer-contract-v1`) are the existing invocation surface; CAC `operations.read_only` maps onto them without adding new ports.

## 6. Pilot selection (Phase 1)

Three representative actual apps selected after inspection:

| Pilot | Role | Language | Why |
|---|---|---|---|
| rein | Python CLI | Python | Read-only by design; integrity harness; ideal `describe`/`health`/`status`/`capabilities` candidate |
| worker | TypeScript service | TypeScript/Bun | `/health` source-proven; governed Work gateway; demonstrates an HTTP status surface |
| mission | Python service | Python/TS | Coordination layer; ALIVE-linked (Living Book); existing `project-understanding.v1` to reconcile against |

At least one pilot (mission) demonstrates existing ALIVE communication without replacing its envelope.

## 7. Next steps (Phase 1)

1. Validate `cultivation-app.schema.json` against the three pilot manifests.
2. Write static `cultivation-app.json` into each pilot repo root.
3. Add read-only adapters: Python adapter for rein, TypeScript adapter for worker, and a Mission projection mapping (no new public port, no source changes to dirty files).
4. Run negative-case contract tests (unapproved call fails closed, ambiguous retry, malformed input, missing dependency).
5. Produce per-pilot adoption reports and one negative-case contract test suite.
6. Stop and report; do not claim ecosystem-wide migration from the pilot.
