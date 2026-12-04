# CAC-02 — Canonical contract v0.2.0

**Status:** Proposed canonical standard for the Cultivation Application Contract.
**Schema:** `C:\Projects\cultivation\schemas\cultivation-app.v0.2.0.schema.json`
**SDKs:** `cultivation` (Python), `@cultivation/cac` (TypeScript/Bun).

## 1. Purpose

Every participating application exposes one machine-readable `cultivation-app.json`
manifest and, where it has a runtime surface, the same ten logical operations.
The contract describes what an application **can currently do**, what it has
**actually demonstrated**, and what remains **unknown**. It is not a promise that
a capability is available or safe to call.

## 2. Manifest location and versioning

- Location: repository root, `cultivation-app.json`.
- `cac_version: "0.2.0"` is canonical.
- The loader accepts `0.1.0` and upgrades it in memory (`source_contract_version` records the original). Nothing is rewritten on disk.
- One standard only: `0.1.0` is superseded, retained as historical evidence.

## 3. Identity (`application`)

Required: `id` (hyphen slug), `name`, `version`, `kind`, `category`, `purpose`,
`purpose_authority`, `owner`, `participation_level`.

`purpose_authority` is one of `software_charter`, `owner_confirmation`, `readme`,
`inferred`, `unverified`, `unknown`. Descriptive metadata is **not** owner intent.

Participation levels: 0 discovered · 1 described · 2 observable · 3 callable
read-only · 4 governed actor · 5 cultivable.

## 4. Capabilities

Each capability declares `id`, `name`, `description`, `side_effects`,
`read_only`, `requires_approval`, `maturity`, `operational_status`,
`accessibility`, `risk` and `evidence`.

- Capability ids may be namespaced with dots (`check.finding.inspect`).
- `read_only` is derived from `side_effects`; a side-effecting capability
  **must** set `requires_approval: true` (constructor/schema enforced).
- Evidence kinds: `source`, `test`, `live-demo`, `docs-only`, `inference`,
  `planned`, `manifest`, `observation`.
- `operational_status` is `verified-working`, `tested-not-demonstrated`,
  `source-inspected-only`, `known-broken` or `unknown`. Without a live run the
  strongest truthful claim is `source-inspected-only`.

## 5. Standard operations

| Operation | Question | Meaning |
|---|---|---|
| `describe` | What are you? | identity, version, purpose, owner, level |
| `capabilities` | What can you do? | capabilities + standard operations |
| `health` | Are you working? | five dimensions + dependencies + problems |
| `readiness` | Can you start work? | derived from infrastructure/functional/operational |
| `status` | What are you doing? | readiness + activity + metrics + source |
| `activity` | What is active? | active operations, queue |
| `metrics` | How well? | quality measures with source/freshness |
| `problems` | What is wrong? | problems, needs, dependencies |
| `dependencies` | What do you need? | declared dependencies |
| `contract` | What contract? | version + manifest |

Transports: CLI (`app cac <operation> --json`), HTTP (`GET /cac/<operation>`),
or an adapter. The semantics are fixed; the transport is interchangeable.
Existing CLI behaviour is preserved; CAC commands are namespaced (`cac`).

## 6. Five health dimensions

| Dimension | Question |
|---|---|
| `infrastructure` | Is the process/runtime up? |
| `functional` | Are the capabilities working? |
| `operational` | Is it doing its work successfully? |
| `quality` | Is the work meeting its standard? |
| `purpose` | Is it contributing to its objective? |

Status vocabulary: `healthy`, `degraded`, `unavailable`, `blocked`, `unknown`,
`unsupported`.

Rules:

- `resolved readiness = f(infrastructure, functional, operational)`. Negative
  statuses dominate (`blocked` > `unavailable` > `degraded`); `healthy` only when
  all three are healthy; `unknown`/`unsupported` never become healthy.
- `understanding = f(quality, purpose)`, reported separately. An app can be
  operationally ready while quality/purpose remain unknown.
- Each observation carries `source`, `observed_at`, `revision`, `expires_at`,
  `qualification` (`declared`/`observed`/`qualified`/`synthetic`/`blocked`).
- A stale observation (`expires_at` in the past) is downgraded to `unknown`.

## 7. Invocation and permissions

- `operations.read_only[]` and `operations.governed[]` describe invocation.
- Governed operations require explicit authorization and fail closed:
  `invoke(capability)` without authorization raises `CAC_DENIED_INVOCATION`.
- Input `/output` schemas are declared; required fields are enforced.
- `permissions.canonical_source_mutation` must be `false` for participating apps
  unless a separate owner decision changes it.
- No new public port, daemon, event bus, database, scheduler, model router or
  authorization system is introduced.

## 8. Structured errors

`CAC_INVALID_MANIFEST`, `CAC_INVALID_VERSION`, `CAC_MALFORMED_CAPABILITY`,
`CAC_DUPLICATE_IDENTITY`, `CAC_DUPLICATE_CAPABILITY`,
`CAC_UNSUPPORTED_OPERATION`, `CAC_UNKNOWN_HEALTH`, `CAC_STALE_OBSERVATION`,
`CAC_DEPENDENCY_UNAVAILABLE`, `CAC_READINESS_MISMATCH`,
`CAC_DENIED_INVOCATION`, `CAC_UNAUTHORISED_SIDE_EFFECT`,
`CAC_EVIDENCE_PROVENANCE`, `CAC_SCHEMA_MISMATCH`.

All errors serialize as `{code, message, details, retryable, fail_closed}`.

## 9. Evidence provenance

A `live-demo` claim requires `observed_at` and `revision`. Evidence timestamps in
the future are rejected. Evidence revision mismatch with the manifest source is
flagged. Source inspection is never upgraded to live proof by the SDK.

## 10. Base application vs composition

Both are supported:

```python
class DocumentProcessor(CultivationApp):
    app_id = "document-processor"
    purpose = "Process and evaluate documents"

    @capability(id="document.analyse", description="Analyse a document",
                input_schema=DocumentInput, output_schema=AnalysisResult)
    def analyse(self, document): ...
```

```python
adapter = CultivationAdapter(
    app_id="legacy-app", name="Legacy App", purpose="...",
    capabilities=[...],
    providers={"health": legacy_health_provider},
)
```

Applications retain native behaviour; the SDK supplies identity, manifest,
validation, health derivation, error taxonomy, invocation boundaries and
instrumentation hooks.

## 11. Compatibility

- Existing v0.1.0 manifests load and normalize.
- Existing Worker/Mission/ALIVE/Inspect/Check interfaces are untouched.
- The manifest is additive; a registry entry is not proof of availability or
  safety; invocation is revalidated at call time.
