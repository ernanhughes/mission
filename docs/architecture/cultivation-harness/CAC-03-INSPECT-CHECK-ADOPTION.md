# CAC-03 — Second pilot batch: Inspect and Check adoption

**Date:** 2026-12-04
**Scope:** bounded, read-only integration. No Inspect inspection was run, no Check review/repair was run, no finding status changed, no model was called.

## 1. Inspect

### 1.1 Identity and purpose

- **Id:** `inspect` · **Version:** 1.0.0 · **Kind:** CLI · **Category:** capability-discovery
- **Purpose authority:** `readme` (README + AGENTS.md).
- **Repository baseline:** `main` / `b880993`; 2 untracked files (`docs/consumer-map-contract.md`, `scripts/build_consumer_map.py`) preserved.

### 1.2 Capability mapping

| Manifest capability | Inspect surface | Side effects | Read-only |
|---|---|---|---|
| `inspect.discover` | `inspect.py discover` | owned-state (output/projects.json) | no |
| `inspect.inspect` | `inspect.py inspect <repo>` | owned-state | no |
| `inspect.aggregate` | `inspect.py aggregate` | owned-state | no |
| `inspect.validate` | `inspect.py validate` | none | **yes** |
| `inspect.snapshot` | `inspect.py snapshot` | owned-state | no |
| `inspect.changes` | `inspect.py changes` | owned-state | no |
| `inspect.daily-report` | `inspect.py daily-report` | owned-state | no |
| `inspect.profile` | `inspect.py profile <repo>` | owned-state | no |
| `inspect.stamp` | `inspect.py stamp <repo>` | shared-state (**writes into target repo**) | no — governed |

Provenance: `capabilities[].evidence` cites `inspect.py` / `schemas/`. The existing
`capabilities.json` artifact remains Inspect's primary product; CAC does not duplicate it.

### 1.3 Existing artifacts used read-only

- `output/projects.json` — discovered repositories (`count`, `generated_at`).
- `output/status.json` — per-repository inspection status (`entries`, `updated_at`, `finished_at`, `status`).

The adapter reads these files only; it never runs an inspection or writes an artifact.

### 1.4 Health / operational surface

| Dimension | Status | Basis |
|---|---|---|
| infrastructure | healthy | CLI entrypoint source-proven |
| functional | unknown | no live inspection during this inventory |
| operational | healthy/unknown | derived from artifact freshness (7-day window); current artifacts are older → unknown |
| quality | unsupported | Inspect reports evidence/gaps, not a quality score |
| purpose | unknown | not evaluated |

Readiness is `unknown` because functional and operational are not both healthy.
This is truthful: Inspect has not been live-exercised in this commission.

### 1.5 Non-duplication and limitations

- CAC does not re-implement inspection, discovery or Pi invocation.
- The adapter is a projection over Inspect's own artifacts.
- `inspect.stamp` remains governed (it mutates a target repo) and is not exposed by the read-only adapter.

## 2. Check

### 2.1 Identity and purpose

- **Id:** `check` · **Version:** 0.1.0 · **Kind:** CLI · **Category:** engineering-review
- **Purpose authority:** `readme`.
- **Repository baseline:** `main` / `aeff74c`; clean.

### 2.2 Capability mapping

Check's own `capabilities --json` reports 7 operations. CAC maps them and the CLI surface:

| Manifest capability | Check surface | Side effects | Read-only |
|---|---|---|---|
| `check.capabilities` | `check capabilities --json` | none | **yes** |
| `check.status` | `check status` | none | **yes** |
| `check.report` | `check report` | none | **yes** |
| `check.history` | `check history` | none | **yes** |
| `check.finding.inspect` | `check finding <id> inspect` | none | **yes** |
| `check.prompt` | `check prompt ...` | none (deterministic) | **yes** |
| `check.run` | `check run` | external (AI review/repair) | no — governed |
| `check.reconcile` | `check reconcile` | owned-state | no — governed |
| `check.finding.recheck` | `check finding <id> recheck` | external (review AI) | no — governed |
| `check.finding.repair` | `check finding <id> repair` | shared-state (worktree/commit) | no — governed |
| `check.finding.defer/dismiss` | `check finding ... defer/dismiss` | owned-state | no — governed |
| `check.config.set` | `check config set` | owned-state | no — governed |

### 2.3 Existing surfaces used read-only

- `check capabilities --json` — probed successfully; returns 7 declared operations with authority/preconditions/availability.
- The adapter does **not** query the PostgreSQL ledger in this commission; finding, repair, budget and pending-work counts remain `unknown`.

### 2.4 Health / readiness

| Dimension | Status | Basis |
|---|---|---|
| infrastructure | healthy | live `check capabilities --json` probe succeeded; 7 capabilities reported |
| functional | unknown | no live review run |
| operational | unknown | ledger not queried |
| quality | unknown | finding/repair measures require ledger reads |
| purpose | unknown | not evaluated |

Readiness is `unknown` because functional and operational are unknown.

### 2.5 What Check explicitly did not do

- No `check run`, `reconcile`, `recheck`, `repair`, `defer`, `dismiss`, `config set` or `migrate`.
- No finding status changed; no repair applied; no budget consumed; no paid model called.
- Check remains the sole writer of its ledger and repair state.

## 3. Evidence separation

| Pilot | Static | Source-observed | Running | Synthetic |
|---|---|---|---|---|
| Inspect | manifest + schema + adapter | `inspect.py` capabilities; output artifacts | none (no inspection executed) | conformance suite |
| Check | manifest + schema + adapter | `check capabilities --json` **probed live** (read-only, no DB/model) | capabilities probe only | conformance suite |

The Check capabilities probe is the only live execution in this batch; it is
read-only and does not touch the ledger, findings, repairs or models.

## 4. Acceptance verdicts

| Criterion | Verdict | Evidence |
|---|---|---|
| Inspect integrated within bounded scope | **PASS** | manifest valid; adapter reads only output/*.json |
| Check integrated within bounded scope | **PASS** | manifest valid; read-only capabilities probe succeeded |
| Existing functionality preserved | **PASS** | no source file modified; untracked Inspect files preserved |
| Missing observations remain unknown | **PASS** | functional/operational/quality/purpose explicitly unknown |
| No repairs/finding changes/paid models | **PASS** | no such command issued |
| No new port/service | **PASS** | adapters are CLIs only |
