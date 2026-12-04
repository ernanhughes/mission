# CAC-01 — Pilot adoption report: REIN (Python CLI)

**Date:** 2026-12-04
**Pilot role:** Python CLI / read-only integrity harness
**Manifest:** `C:\Projects\rein\cultivation-app.json`
**Adapter:** `C:\Projects\rein\cac_adapter.py`
**Repository baseline:** `main` / `0d37eab` (1 untracked: `scripts/readonly_refresh.py` — preserved)

## 1. What was added

| Artifact | Purpose |
|---|---|
| `cultivation-app.json` | Static CAC v0.1.0 manifest: identity, purpose, six capabilities, read-only operations, health/dependencies, permissions, source revision, conformance |
| `cac_adapter.py` | Read-only adapter exposing `describe`, `health`, `status`, `capabilities`, `problems`, `permissions`, `conformance`, `selftest` |

No existing REIN source, CLI command, test, config or store was modified. The untracked `scripts/readonly_refresh.py` was not touched.

## 2. Capabilities declared

| Capability | Maturity | Operational status | Risk | Evidence |
|---|---|---|---|---|
| `inventory` | implemented | source-inspected-only | read-only | `src/rein/cli.py` `cmd_inventory` / `inv.inventory` |
| `scan` | implemented | source-inspected-only | read-only | `src/rein/cli.py` `cmd_scan` / `detectors.scan_snapshot` |
| `cases` | implemented | source-inspected-only | read-only | `src/rein/cli.py` `cmd_cases` |
| `investigate` | implemented | source-inspected-only | read-only | `src/rein/cli.py` `cmd_investigate` (supports `--dry-run`) |
| `qualify` | implemented | source-inspected-only | read-only | `src/rein/cli.py` `cmd_qualify` |
| `report` | implemented | source-inspected-only | read-only | `src/rein/cli.py` `cmd_report` / `reporting.build_report` |

All six capabilities are `read_only: true`; the manifest declares no governed operations. REIN's design contract ("target repositories are never modified") is preserved.

## 3. Evidence classification (running vs synthetic vs static)

| Evidence type | What was actually done |
|---|---|
| **Static** | Manifest authored from source + README; schema validated; negative-case tests run |
| **Source-observed** | CLI commands, exit codes (0 ok / 2 invalid / 3 blocked) and read-only behaviour verified by reading `src/rein/cli.py` |
| **Running** | **None.** No REIN command was executed against a real target during this pilot; no live `rein inventory` was run |
| **Synthetic** | Negative-case contract tests use structural checks only |

**Honest qualification:** `operational_status: source-inspected-only`. No live demonstration is claimed.

## 4. Conformance results

- **Schema validation:** PASS (`jsonschema` against `cultivation-app.schema.json`)
- **Negative-case contract tests (5/5 pass):**
  1. unapproved governed operation — PASS (no governed operations; all capabilities read-only)
  2. ambiguous retry — PASS (every capability declares a boolean `read_only`)
  3. malformed input — PASS (capabilities declare inputs or `unverified_reason`)
  4. missing dependency — PASS (`health.dependencies` declared)
  5. canonical source mutation prohibited — PASS (`canonical_source_mutation: false`)
- **Adapter selftest:** `all_negative_passed: true`, `schema_valid: true`, `conformance_level: 2`

## 5. Read-only adapter behaviour

```
python cac_adapter.py describe      -> identity/purpose/owner/participation level
python cac_adapter.py health        -> readiness (ready, source-proven), dependencies, problems
python cac_adapter.py status        -> activity/quality/source revision
python cac_adapter.py capabilities  -> six capabilities + read-only operations
python cac_adapter.py problems      -> known problems + needs/blockers
python cac_adapter.py permissions   -> read_only_profile, no canonical mutation, fail-closed
python cac_adapter.py conformance   -> level 2 observed, negative test results
python cac_adapter.py selftest      -> schema validation + negative tests
```

No network call, no service start, no write outside the adapter's own stdout.

## 6. Compatibility preservation

- No REIN CLI command changed.
- No test changed.
- No store or evidence directory written.
- No dependency added (adapter uses stdlib; optional `jsonschema` for validation only).
- Dirty `scripts/readonly_refresh.py` preserved untouched.

## 7. Rollback path

Delete the two added files (`cultivation-app.json`, `cac_adapter.py`). No other file was touched, so rollback is complete and trivial.

## 8. Next steps (separate authorization)

- Level 3 (callable): expose a read-only `rein status` command that emits the CAC health object, or have Mission call `cac_adapter.py capabilities` read-only. **Not authorized here.**
- Live qualification: run one read-only `rein inventory` against a temporary fixture to upgrade `operational_status` from `source-inspected-only` to `tested-not-demonstrated`. **Not authorized here.**
