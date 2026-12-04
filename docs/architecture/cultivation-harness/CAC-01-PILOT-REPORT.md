# CAC-01 — Three-pilot qualification report

**Date:** 2026-12-04
**Commission:** CAC-00/01 (Universal Application Contract)
**Status:** Phase 1 pilot complete; **stopped for review** per the local agent instruction.
**Authorization boundary preserved:** no commit, push, service restart, inference, production write, database migration, deployment or HARNESS-02B action.

## 1. What was built

| Deliverable | Location | Status |
|---|---|---|
| CAC JSON Schema (draft-07) | `mission/docs/architecture/cultivation-harness/schemas/cultivation-app.schema.json` | Complete; validates all three pilots |
| Inventory (narrative) | `.../CAC-00-INVENTORY.md` | Complete (48 repositories) |
| Inventory (machine-readable) | `.../CAC-00-INVENTORY.json` | Complete |
| Gap matrix | `.../CAC-00-GAP-MATRIX.md` | Complete |
| Contract reconciliation | `.../CAC-00-CONTRACT-RECONCILIATION.md` | Complete |
| Pilot manifest — REIN | `C:\Projects\rein\cultivation-app.json` | Schema valid; level 2 observed |
| Pilot manifest — Worker | `C:\Projects\worker\cultivation-app.json` | Schema valid; level 2 observed |
| Pilot manifest — Mission | `C:\Projects\mission\cultivation-app.json` | Schema valid; level 1 declared |
| Python read-only adapter | `C:\Projects\rein\cac_adapter.py` | Selftest passes |
| TypeScript read-only adapter | `C:\Projects\worker\cac-adapter.ts` | Selftest passes |
| Negative-case suite | `.../test_cac_contracts.py` | All checks pass |
| Individual adoption reports | `.../CAC-01-ADOPTION-REIN.md`, `-WORKER.md`, `-MISSION.md` | Complete |
| Mission catalogue projection | `.../CAC-02-MISSION-CATALOGUE.md` | Complete (documented; implementation deferred) |

## 2. Exact test results

### 2.1 Contract test suite (`python test_cac_contracts.py`)

```
== rein -> C:\Projects\rein\cultivation-app.json ==
ok: rein: schema valid
    negative[unapproved governed operation]: ok
    negative[ambiguous retry]: ok
    negative[malformed input]: ok
    negative[missing dependency]: ok
    negative[canonical source mutation prohibited]: ok

== worker -> C:\Projects\worker\cultivation-app.json ==
ok: worker: schema valid
    (same 5/5 negative cases pass)

== mission -> C:\Projects\mission\cultivation-app.json ==
ok: mission: schema valid
    (same 5/5 negative cases pass)

ALL CAC CONTRACT CHECKS PASSED
```

Run: `cd C:\Projects\mission\docs\architecture\cultivation-harness; python test_cac_contracts.py` → exit 0.

### 2.2 Python adapter (`python C:\Projects\rein\cac_adapter.py selftest`)

```json
{
  "all_negative_passed": true,
  "conformance_level": 2,
  "manifest": "C:\\Projects\\rein\\cultivation-app.json",
  "schema_error": null,
  "schema_valid": true
}
```

`describe` and `health` were also exercised and returned the manifest-derived objects (see adoption report).

### 2.3 TypeScript adapter (`bun C:\Projects\worker\cac-adapter.ts selftest`)

```json
{
  "manifest": "C:\\Projects\\worker\\cultivation-app.json",
  "schema_valid": true,
  "all_negative_passed": true,
  "conformance_level": 2
}
```

### 2.4 Negative-case coverage

| Case | What it proves | REIN | Worker | Mission |
|---|---|---|---|---|
| Unapproved governed operation | Governed ops require approval; read-only surface does not submit | PASS (no governed ops) | PASS (`work-submit` gated) | PASS (HARNESS-02B gate) |
| Ambiguous retry | Every capability declares `read_only`; governed ops cannot silently repeat | PASS | PASS | PASS |
| Malformed input | Capabilities declare inputs (or `unverified_reason`); malformed request rejected | PASS | PASS | PASS |
| Missing dependency | `health.dependencies` declared; missing dependency surfaces unavailable | PASS | PASS | PASS |
| Canonical source mutation prohibited | `permissions.canonical_source_mutation is false` | PASS | PASS | PASS |

## 3. Evidence separation (running / synthetic / static)

| Pilot | Static | Source-observed | Running | Synthetic |
|---|---|---|---|---|
| REIN | Manifest + schema + negative tests | CLI commands and exit codes in `src/rein/cli.py` | None (no REIN command executed) | Negative tests structural |
| Worker | Manifest + schema + negative tests | `/health`, `/v1/work` contracts in `src/server/server.ts` | None (service not started; adapter can probe if running) | Negative tests structural |
| Mission | Manifest + schema + negative tests | `/api/harness/project-understanding`, app registry, cultivation tables | None (no restart/probe) | Negative tests structural + existing deterministic test evidence |

**No live operational claim is made.** `operational_status` is `source-inspected-only` for all declared capabilities. The manifests say so explicitly.

## 4. Conformance summary

| Pilot | Participation level | Basis | Schema | Negative cases |
|---|---|---|---|---|
| REIN | 2 — observable | observed (read-only CLI chain source-proven) | valid | 5/5 |
| Worker | 2 — observable | observed (`/health` source-proven; not live-probed) | valid | 5/5 |
| Mission | 1 — described | declared (static manifest; existing project-understanding documented) | valid | 5/5 |

## 5. Compatibility and preservation

- No existing application behaviour replaced or modified.
- No commit, push, service restart, inference, database migration, deployment or HARNESS-02B action.
- Dirty worktrees preserved: Mission (8 R1 documentation entries), REIN (1 untracked script), Inspect (2 untracked files), worker-smoke (1 untracked answer), Stephanie (feature branch).
- No secrets or manuscript text placed in manifests, adapters or test output.
- Manifests contain only source-observation metadata, capability descriptions and public contract shapes.

## 6. Fail-closed behaviour

- All unapproved governed operations fail closed by declaration (no governed capability is exposed by the read-only adapters).
- Ambiguous retries cannot silently repeat a side effect (governed ops require approval; read-only ops are idempotent).
- Malformed input is rejected (schema `extra=forbid` precedents recorded).
- Missing dependencies are surfaced as unavailable, never inferred healthy.

## 7. Deliberate exclusions

- Media repositories (`movies`, `music`, `youtube-videos`), books (`fine-tuning`), demos (`zeromodel-demos`), archives (`mission-backup-*`) and smoke fixtures (`worker-smoke`) are Tier 0 / excluded.
- Libraries and experiments get static manifests only when/if promoted.
- Uninspected repos (`pi-agents`, `possibility`, `inspect-worktrees`) remain Level 0 until source inspection.

## 8. Stop condition and next authorization decision

This report stops at a reviewable pilot, as instructed. The following require **separate owner authorization**:

1. **Mission live CAC surface** — add a read-only `/api/cac/describe` or project manifests into `/api/harness/project-understanding` (source edit; wait for the dirty R1 tree to be clean).
2. **Level 3 callable** — invoke qualified read-only operations from Mission.
3. **Phase 3 rollout** — extend manifests to the next batch (writer, workbench, alive, check, inspect, next, reader, praxis, sidecar).
4. **HARNESS-02B** — remains NOT APPROVED and is not affected by this initiative.

**Recommendation:** accept the three pilots, then authorize Phase 3 in small batches beginning with `inspect` (already emits `capabilities.json`) and `check` (read-only ledger), while `mission` gets its live CAC surface once the R1 documentation tree is committed.
