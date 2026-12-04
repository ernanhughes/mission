# CAC-01 — Pilot adoption report: Worker (TypeScript/Bun service)

**Date:** 2026-12-04
**Pilot role:** TypeScript service with an existing HTTP status surface
**Manifest:** `C:\Projects\worker\cultivation-app.json`
**Adapter:** `C:\Projects\worker\cac-adapter.ts`
**Repository baseline:** `main` / `e1f5e54` (clean)

## 1. What was added

| Artifact | Purpose |
|---|---|
| `cultivation-app.json` | Static CAC v0.1.0 manifest: identity, purpose, five capabilities, read-only operations + one governed operation, health/dependencies, permissions, source revision, conformance |
| `cac-adapter.ts` | Read-only Bun/TypeScript adapter exposing `describe`, `health`, `status`, `capabilities`, `problems`, `permissions`, `conformance`, `selftest`; optional live `/health` probe |

No Worker source, test, config or `worker.cmd` was modified.

## 2. Capabilities declared

| Capability | Maturity | Operational status | Risk | Read-only |
|---|---|---|---|---|
| `work-health` | implemented | source-inspected-only | read-only | yes |
| `work-transport` | implemented | source-inspected-only | read-only | yes |
| `work-submit` | implemented | source-inspected-only | external-side-effects | **no (governed)** |
| `work-get` | implemented | source-inspected-only | read-only | yes |
| `work-context` | implemented | source-inspected-only | read-only | yes |

`work-submit` is declared as a **governed** operation requiring approval (`Mission Work Outcome envelope + Work authorization`). The read-only CAC surface does not expose submission.

## 3. Evidence classification (running vs synthetic vs static)

| Evidence type | What was actually done |
|---|---|
| **Static** | Manifest authored from source + README + AGENTS laws; schema validated; negative-case tests run |
| **Source-observed** | `GET /health`, `GET /health/transport`, `POST /v1/work`, `GET /v1/work/:id`, `GET /v1/work/:id/context` verified by reading `src/server/server.ts` and `src/context/context-viewer.js` |
| **Running** | **Optional probe only.** The adapter can call `GET /health` if Worker is running; during this pilot the service was not started. A not-running service is reported `unknown`, never inferred as healthy |
| **Synthetic** | Negative-case contract tests use structural checks only |

**Honest qualification:** `operational_status: source-inspected-only` for all capabilities. `/health` is source-proven but was **not live-probed** during this read-only inventory (no service start was authorized). The adapter reports `live_health` only when a running service answers.

## 4. Conformance results

- **Schema validation:** PASS (`jsonschema` against `cultivation-app.schema.json`)
- **Negative-case contract tests (5/5 pass):**
  1. unapproved governed operation — PASS (`work-submit` requires approval; read-only surface does not submit)
  2. ambiguous retry — PASS (every capability declares a boolean `read_only`; governed submission cannot silently repeat)
  3. malformed input — PASS (capabilities declare inputs)
  4. missing dependency — PASS (`health.dependencies` declared: Bun, model routes, OpenCode/Pi)
  5. canonical source mutation prohibited — PASS
- **Adapter selftest (Bun):** `all_negative_passed: true`, `schema_valid: true`, `conformance_level: 2`

## 5. Read-only adapter behaviour

```
bun cac-adapter.ts describe      -> identity/purpose/owner/participation level
bun cac-adapter.ts health        -> declared health + optional live GET /health (unavailable => unknown)
bun cac-adapter.ts status        -> activity/quality/source revision
bun cac-adapter.ts capabilities  -> five capabilities + read-only/governed operations
bun cac-adapter.ts problems      -> known problems + needs/blockers
bun cac-adapter.ts permissions   -> read_only_profile, governed submit approval, fail-closed
bun cac-adapter.ts conformance   -> level 2 observed, negative test results
bun cac-adapter.ts selftest      -> schema validation + negative tests
```

The live probe is a bounded `GET /health` with a 3-second timeout. No `POST /v1/work`, no model call, no write.

## 6. Compatibility preservation

- No Worker source, schema, executor, model policy or test changed.
- Existing contracts (`worker.work-request.v1`, `worker.work-result.v1`, `context-viewer-contract-v1`) untouched.
- No new port; the manifest and adapter reuse the existing 127.0.0.1:7317 surface.
- Clean worktree remains clean.

## 7. Rollback path

Delete the two added files (`cultivation-app.json`, `cac-adapter.ts`). No other file was touched.

## 8. Next steps (separate authorization)

- Level 3 (callable read-only): expose a `GET /cac/capabilities` route serving the manifest-derived capability list on the existing port. **Not authorized here.**
- Live qualification: start Worker and probe `GET /health` to upgrade readiness from source-proven to operationally observed. **Not authorized here** (service start requires approval).
- Governed actor (Level 4): `work-submit` remains governed and must reuse the existing Work authorization; no relaxation is proposed.
