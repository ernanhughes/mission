# CAC-02 — Pilot consolidation record (REIN and Worker)

**Date:** 2026-12-04
**Purpose:** Demonstrate that adoption reduces application-specific code by moving shared behaviour into the SDK, while preserving native behaviour.

## 1. REIN (Python CLI)

| Item | Before (CAC-01) | After (CAC-02) |
|---|---|---|
| Adapter | `C:\Projects\rein\cac_adapter.py` (~280 lines) | `C:\Projects\rein\cac_adapter.py` (**51 lines**) |
| Manifest | v0.1.0 | v0.2.0 (canonical) |
| Manifest/validation | Adapter loaded JSON + hand-rolled structural validation | SDK `load_manifest` + canonical schema |
| Negative tests | Adapter embedded 5 structural negative cases + selftest | SDK conformance suite (`selftest`, 15 cases) |
| CLI plumbing | Hand-written command dispatch + JSON printing | SDK `run_cac_cli` |
| Health | Static `health` block | Five-dimension manifest, SDK-derived readiness/understanding |

**Common code reused:** manifest loading/normalization, schema validation, capability registry, standard operations, error taxonomy, conformance suite, CLI.
**Application-specific code retained:** identity/purpose binding, manifest path, capability list served from the manifest.
**Duplicated code removed:** the standalone structural validator, the bespoke negative-case checks, the CLI dispatcher.
**Additional dependencies:** `cultivation` (local package; stdlib-only at runtime).
**Test coverage:** `python cac_adapter.py selftest` → 15/15 foundation cases pass; manifest validates against the v0.2.0 schema.
**Backward compatibility:** no REIN CLI command, store, test or config changed; the adapter is additive.

## 2. Worker (TypeScript/Bun service)

| Item | Before (CAC-01) | After (CAC-02) |
|---|---|---|
| Adapter | `C:\Projects\worker\cac-adapter.ts` (~350 lines) | `C:\Projects\worker\cac-adapter.ts` (**104 lines**) |
| Manifest | v0.1.0 | v0.2.0 (canonical) |
| Manifest/validation | Adapter duplicated structural validation + 5 negative cases | SDK `loadManifest` + conformance suite |
| CLI plumbing | Hand-written command dispatch + JSON printing | SDK `runCacCli` |
| Health probe | Adapter merged a live `/health` fetch | Retained (one application-specific behaviour) |
| Capabilities | Adapter read manifest directly | Adapter serves manifest capabilities; SDK supplies standard operations |

**Common code reused:** manifest loading/normalization, structural validation, capability model, standard operations, error taxonomy, conformance suite, CLI.
**Application-specific code retained:** the bounded live `GET /health` probe and its merge into `infrastructure`.
**Duplicated code removed:** the adapter's private schema validator, negative-case implementations and command dispatcher.
**Additional dependencies:** the local TypeScript SDK (`../cultivation/typescript/src`). No new runtime dependency; Bun built-ins only.
**Test coverage:** `bun cac-adapter.ts selftest` → 16/16 (15 foundation + manifest structure); `bun test` in the SDK → 11/11.
**Backward compatibility:** no Worker source, schema, executor, model policy or test changed; no new port; `/v1/work` semantics untouched.

## 3. Net code movement

| Measure | Approximate |
|---|---:|
| Application-specific adapter lines before (REIN + Worker) | ~630 |
| Application-specific adapter lines after (REIN + Worker) | 155 |
| Reduction | ~75% |
| Shared SDK lines (one-time, both languages) | 3,177 |
| Shared behaviour now testable once | manifest, health, invocation, errors, conformance, CLI |

The SDK is a one-time cost shared by all future adopters. The per-application
adapter is now dominated by identity, manifest binding and (where needed) one
provider function.

## 4. What was deliberately not changed

- REIN remains read-only toward target repositories.
- Worker remains loopback-only and governed for `POST /v1/work`.
- Neither adapter starts a service, calls a model, or writes outside its own process.
- The Worker live probe is optional and reports `unknown`, never healthy, when the service is not running.

## 5. Verification commands

```powershell
# REIN
$env:PYTHONPATH='C:\Projects\cultivation\src'
cd C:\Projects\rein
python cac_adapter.py selftest

# Worker
cd C:\Projects\worker
bun cac-adapter.ts selftest

# SDK tests
cd C:\Projects\cultivation
$env:PYTHONPATH='C:\Projects\cultivation\src'
python -m pytest tests -q
cd typescript; bun test
```
