# CAC-03 — Conformance results

**Date:** 2026-12-04
**Environment:** Windows 11, Python 3.13.15, Bun 1.4.3, `jsonschema` installed.
**Scope:** deterministic tests and read-only probes only. No model call, no review run, no inspection run, no service restart, no commit.

## 1. Exact commands and results

| Command | Result |
|---|---|
| `cd C:\Projects\cultivation; $env:PYTHONPATH='C:\Projects\cultivation\src'; python -m pytest tests -q` | **14 passed, 0 failed**, exit 0 (14 dots; only a pre-existing AnyIO deprecation warning) |
| `cd C:\Projects\cultivation\typescript; bun test` | **11 pass, 0 fail**, 21 `expect()` calls, 1 file |
| `cd C:\Projects\rein; python cac_adapter.py selftest` | **15 passed, 0 failed** |
| `cd C:\Projects\worker; bun cac-adapter.ts selftest` | **16 passed, 0 failed** (15 foundation + manifest structure) |
| Manifest schema validation (6 manifests) | **6/6 VALID** against `cultivation-app.v0.2.0.schema.json` |
| `cd C:\Projects\inspect; python cac_adapter.py health` | five dimensions returned; readiness `unknown`; operational `unknown` (artifacts stale) |
| `cd C:\Projects\check; python cac_adapter.py health` | infrastructure `healthy` via live read-only `check capabilities --json` (7 capabilities); readiness `unknown` |
| `cd C:\Projects\check; python cac_adapter.py metrics` | `declared capabilities = 7` |
| `python cac_catalogue.py matrix` | 48 rows; SDK detected; all manifests read |

## 2. Foundation conformance suite (15 cases)

| # | Case | What it proves | Python | TypeScript |
|---:|---|---|---|---|
| 1 | `valid_application_identity` | valid id/name/purpose accepted | PASS | PASS |
| 2 | `duplicate_application_identity` | duplicate id rejected | PASS | PASS |
| 3 | `invalid_contract_version` | unsupported version rejected | PASS | PASS |
| 4 | `malformed_capability` | bad capability rejected | PASS | PASS |
| 5 | `duplicate_capability_id` | duplicate capability rejected | PASS | PASS |
| 6 | `unsupported_operation` | unknown invocation rejected | PASS | PASS |
| 7 | `unknown_health` | empty health is `unknown`, not healthy | PASS | PASS |
| 8 | `stale_observation` | stale → `unknown` | PASS | PASS |
| 9 | `dependency_failure` | required dependency unavailable → readiness unavailable | PASS | PASS |
| 10 | `misreported_readiness` | declared readiness contradicting dimensions rejected | PASS | PASS |
| 11 | `structured_error_handling` | failure serializes with code + fail_closed | PASS | PASS |
| 12 | `schema_mismatch` | missing required input rejected | PASS | PASS |
| 13 | `denied_invocation` | governed call without authorization denied | PASS | PASS |
| 14 | `unauthorised_side_effect` | side effect without approval rejected | PASS | PASS |
| 15 | `evidence_provenance` | `live-demo` without time/revision flagged | PASS | PASS |

Supplementary when a manifest is supplied: `supplied_manifest_structure` (Worker: PASS).

## 3. Semantic equivalence across languages

Both SDKs implement the same constants, status vocabulary, readiness derivation,
error codes, evidence rules, invocation denial and conformance cases. The suites
are independent implementations (Python dataclasses vs TypeScript classes), and
both pass the same 15 cases. This demonstrates equivalent *contract semantics*,
not identical runtime behaviour; transport and concurrency remain language-specific.

## 4. What these tests do not prove

- No live model, review, inspection or work submission was performed.
- No independent reproduction by a second reviewer.
- `source-inspected-only` remains the strongest capability claim for most apps.
- The Check capabilities probe is the only live execution; it does not touch the ledger, findings, repairs or models.
- Schema validation is necessary but not sufficient for runtime equivalence.

## 5. Reproduce

```powershell
# Python SDK
cd C:\Projects\cultivation
$env:PYTHONPATH='C:\Projects\cultivation\src'
python -m pytest tests -q

# TypeScript SDK
cd C:\Projects\cultivation\typescript
bun test

# REIN
cd C:\Projects\rein
$env:PYTHONPATH='C:\Projects\cultivation\src'
python cac_adapter.py selftest

# Worker
cd C:\Projects\worker
bun cac-adapter.ts selftest

# Inspect / Check
cd C:\Projects\inspect; $env:PYTHONPATH='C:\Projects\cultivation\src'; python cac_adapter.py health
cd C:\Projects\check;  $env:PYTHONPATH='C:\Projects\cultivation\src'; python cac_adapter.py health
```
