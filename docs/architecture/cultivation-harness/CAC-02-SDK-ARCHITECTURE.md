# CAC-02 — Shared SDK architecture decision record (ADR-001)

**Status:** Accepted for the pilot stage.
**Decision:** Create a dedicated **library** repository, `C:\Projects\cultivation`, holding the canonical schema, Python SDK, TypeScript SDK, templates and conformance suite. It is not a service and introduces no runtime, bus, database, scheduler, model router or authorization system.

## 1. Problem

CAC-00/01 produced one manifest and one adapter per pilot. Scaling that pattern
to 48 projects would create 48 slightly different interpretations of health,
capabilities and invocation — a new maintenance problem. The commission asks for
a small, reusable foundation per supported language, with inheritance,
composition, decorators and wrappers.

## 2. Options considered

| Option | Pros | Cons | Verdict |
|---|---|---|---|
| **A. Extend `C:\Projects\ai`** | Existing shared library; already used by Capsule | Python-only; its purpose is embeddings/retrieval/memory, not app contracts; cannot host the TypeScript SDK; couples contract to intelligence runtime | Rejected |
| **B. Extend `C:\Projects\cortex` (`cortex-core`)** | Already exposes plugin/health contracts; Python package layout | A cognitive runtime, not a contract library; Python-only; early foundation slice; coupling app contracts to a runtime | Rejected |
| **C. New package inside an application repo (e.g. Mission or Worker)** | No new repo | Language-specific; makes one app the owner of an ecosystem standard; weakens neutrality | Rejected |
| **D. New library repo `C:\Projects\cultivation`** | Language-independent home for schema + Python + TS + templates + conformance; neutral ownership; small surface | One new repository | **Selected** |

## 3. Why a new repository is necessary

1. **Language independence.** The contract must be identical in Python and TypeScript. No existing repository hosts both.
2. **Single canonical standard.** Splitting the Python SDK into `ai` and the TypeScript SDK elsewhere would create two homes for one contract.
3. **Neutrality.** The contract is ecosystem-wide; hosting it inside Mission, Worker or `ai` would make one application the authority over all others.
4. **It is a library, not a service.** It adds no runtime, port, daemon, database, bus, scheduler, model route or authorization system. It reuses ALIVE/PostgreSQL/Worker/Mission for those concerns.

The new directory is a plain library repo; it was not `git init`-ed or committed during this commission (no commits authorized).

## 4. Package layout

```
C:\Projects\cultivation\
  schemas/cultivation-app.v0.2.0.schema.json
  src/cultivation/                 # Python SDK (pip install -e .)
    contract.py errors.py evidence.py health.py
    capability.py manifest.py app.py conformance.py
  typescript/src/                  # TypeScript/Bun SDK
    contract.ts errors.ts evidence.ts health.ts
    capability.ts manifest.ts app.ts conformance.ts
  templates/                       # six minimal templates
  experiments/app-understanding/   # bounded offline evaluation
  tests/ + typescript/tests/       # foundation + conformance tests
```

## 5. What the SDK supplies vs what the application supplies

| SDK supplies | Application supplies |
|---|---|
| identity, description, manifest generation | business functionality |
| capability registration + typed contracts | specific capabilities |
| schema validation | domain input/output schemas |
| five-dimension health + readiness derivation | dependency-specific checks |
| standard operations + JSON CLI/HTTP mappings | transport wiring (templates show it) |
| structured errors + fail-closed invocation | domain error conditions |
| evidence provenance checks | domain evidence |
| instrumentation hooks | quality evaluation criteria |
| contract version negotiation | — |

## 6. Supported adoption styles

- **Inheritance:** subclass `CultivationApp`, decorate methods with `@capability`.
- **Composition:** `CultivationAdapter` with provider callables and explicit capabilities.
- **Decorator/registration (TypeScript):** `defineCapability` + `registerCapability`.
- **External wrapper:** legacy CLI wrapper template (read-only subprocess).
- **Static manifest:** manifest only, Level 1, no runtime claims.

## 7. Semantics fixed by the SDK

- `unsupported` never becomes `healthy`; readiness is derived, not declared.
- Side effects require approval; the constructor rejects a side-effecting
  capability without it.
- Governed invocation without authorization raises `CAC_DENIED_INVOCATION`.
- `live-demo` evidence requires `observed_at` + `revision`; future timestamps
  are rejected.
- Stale observations downgrade to `unknown`.

## 8. Concurrency and transport

The SDK is synchronous and in-process. HTTP mappings are templates, not a
runtime. No background loop, queue or scheduler is added. Applications keep
their own concurrency model and transports.

## 9. Consequences

- Positive: one contract, one conformance suite, lower per-app code, consistent
  semantics across languages, explicit evidence and uncertainty.
- Negative: one more repository to version; the manifest can be larger than the
  equivalent README facts; adoption still requires a per-app review.
- Neutral: existing app behaviour is preserved; no interface is replaced.

## 10. Reuse of existing mechanisms

| Concern | Existing owner | CAC behaviour |
|---|---|---|
| Events | ALIVE fabric | `events` references; no new bus |
| Durable state | PostgreSQL | app-owned; CAC reads references only |
| Execution | Worker | governed operations map to Worker/Mission auth |
| Coordination | Mission | catalogue projection, not a second registry |
| Capability discovery | Inspect | CAC maps Inspect's `capabilities.json` |
| Review ledger | Check | read-only adapter; Check remains sole writer |
| Authorization | Mission Work Outcome / HARNESS gates | CAC never relaxes them |
