# CAC-02 — Contract reconciliation report

**Date:** 2026-12-04
**Status:** Complete. **The original CAC v0.1 reference ZIP was not supplied** at any point during CAC-00/01 or CAC-02/03; `e:\Users\ernan\Downloads` contains only `03-rollout-commission.md` and `PROMPT-FOR-LOCAL-AGENT.md`. The original ZIP contents are **not invented**; this report reconciles the implemented contract against the actual repositories and the commission text.

## 1. Sources compared

| Source | Location | Status |
|---|---|---|
| Commission text | `03-rollout-commission.md`, `PROMPT-FOR-LOCAL-AGENT.md` | Available |
| Provisional implemented schema | `mission/docs/architecture/cultivation-harness/schemas/cultivation-app.schema.json` | Available (v0.1.0, superseded) |
| Canonical schema | `cultivation/schemas/cultivation-app.v0.2.0.schema.json` | New (v0.2.0) |
| Mission project understanding | `mission/backend/mission_control/api/harness.py` (`mission.harness-project-understanding.v1`) | Available |
| Worker contracts | `worker/src/schema`, `src/server/server.ts` (`worker.work-request.v1`, `worker.work-result.v1`, Context Viewer v1) | Available |
| ALIVE event fabric | `alive/alive/` (`event_type` payloads, durable log, pub/sub caveat) | Available |
| Inspect capability schema | `inspect/schemas/capability.schema.json` | Available |
| Check capability contract | `check/src/check/cli.py` (`check capabilities --json`) | Available |
| Mission application registry / cultivation tables | `mission/backend/mission_control/models.py` | Available |

## 2. Field-by-field reconciliation

### 2.1 Identity and purpose

| Canonical field | Provisional v0.1.0 | Mission `project-understanding.v1` | Inspect | Worker | Decision |
|---|---|---|---|---|---|
| `application.id` | lowercase slug | project id | repository id | — | Reuse stable id; app ids hyphen-only |
| `application.name` | display name | `identity.name` | `repository` display | — | Display only |
| `application.purpose` | free text | `intent.purpose` (confirmed charter/owner) | — | README/DESIGN | Prefer confirmed authority; else `readme`/`unverified` |
| `application.purpose_authority` | enum | `intent.status` + `authority` | — | — | Aligned: `software_charter`, `owner_confirmation`, `readme`, `inferred`, `unverified`, `unknown` |
| `application.owner` | string | project ownership | — | — | Owner retains data/state |
| `application.participation_level` | 0–5 | cultivation gate (preflight/blocked) | — | — | New explicit level; mapped to lifecycle |

### 2.2 Capabilities

| Canonical field | Provisional | Inspect capability schema | Check `capabilities --json` | Decision |
|---|---|---|---|---|
| `capabilities[].id` | hyphen slug | `id` hyphen slug | `operation` dotted | **Widened to allow dots** (`^[a-z0-9][a-z0-9-_.]*$`) to map Check without renaming |
| `capabilities[].maturity` | enum | same enum | — | Reuse Inspect enum |
| `capabilities[].operational_status` | enum | same enum | `current_availability` | Reuse Inspect enum; Check availability maps to activity |
| `capabilities[].accessibility` | enum list | same enum | `required_authority` | Reuse Inspect |
| `capabilities[].risk` | enum | same enum | `cost_and_resources` | Reuse Inspect risk vocabulary |
| `capabilities[].evidence` | array | `evidence[]` | `purpose`/contracts | Reuse Inspect evidence kinds; add `manifest`/`observation` |
| `capabilities[].side_effects` + `read_only` | v0.1 had `risk` only | `risk` | authority/cost | **New explicit invocation contract**; `read_only` derived from `side_effects`, cannot be mis-declared |
| `capabilities[].requires_approval` | absent | absent | authority | **New**; a side-effecting capability must require approval (schema-enforced) |

### 2.3 Health

| Canonical | Provisional | Mission | Worker | ALIVE | Decision |
|---|---|---|---|---|---|
| `health.dimensions.{infrastructure,functional,operational,quality,purpose}` | single `readiness` | health observations | `/health` | events | **New five-dimension model**; v0.1 `readiness` upgraded to `infrastructure` |
| `health.readiness` (derived) | declared | — | — | — | **Derived from the operational trio**, never declared independently |
| `health.understanding` (derived) | — | — | — | — | Quality + purpose signal, separate from readiness |
| `health.dependencies[]` | present | — | — | — | Preserved |
| `health.problems[]` | present | attention items | — | — | Preserved |
| freshness (`observed_at`, `revision`, `expires_at`) | present | observation metadata | — | event timestamps | Reused; stale observations downgrade to `unknown` |

**Status vocabulary** (six states): `healthy`, `degraded`, `unavailable`, `blocked`, `unknown`, `unsupported`. `unsupported` never counts as healthy; `unknown` is not `working`.

### 2.4 Operations and invocation

| Canonical | Provisional | Worker | Mission | Decision |
|---|---|---|---|---|
| `operations.read_only[]` | present (v0.1) | GET `/health`, GET `/v1/work/:id` | preflight/project-understanding | Reuse; invocation contracts are narrower than descriptive capabilities |
| `operations.governed[]` | present | POST `/v1/work` | Work Envelope | Reuse; `requires_approval: true` enforced |
| `input_schema` / `output_schema` | present | work-request/result v1 | preflight model | Reuse JSON Schema subset |
| invocation default | denied | authorization | envelope/HARNESS-02B | **Fail-closed**: governed calls without authorization raise `CAC_DENIED_INVOCATION` |
| standard operations | absent | — | — | **New**: `describe`, `capabilities`, `health`, `readiness`, `status`, `activity`, `metrics`, `problems`, `dependencies`, `contract` |

### 2.5 Events and cooperation

| Canonical | Provisional | ALIVE | Decision |
|---|---|---|---|
| `events.emits/consumes/bus` | present | `event_type` payloads, durable log, pub/sub may drop | Reference ALIVE; do not replace envelope or assume reliable pub/sub |
| `events.event_schema` | nullable | — | Nullable; no new bus introduced |

### 2.6 Permissions and safety

| Canonical | Provisional | Mission | Decision |
|---|---|---|---|
| `permissions.allowed_effects` | present | `decision.allowed_effects` (`read_only_profile`, `candidate_artifact`) | Reuse vocabulary |
| `permissions.canonical_source_mutation` | false | false | Preserved |
| `permissions.approval_requirements` | present | HARNESS-02B | Preserved |
| `permissions.fail_closed` | true | fail-closed | Preserved; SDK enforces |

## 3. Incompatible definitions recorded

| Issue | Resolution |
|---|---|
| Provisional capability ids disallowed dots; Check uses dotted operation names (`check.finding.inspect`) | Canonical v0.2.0 allows dots in capability ids only; application ids stay hyphen-only |
| Provisional `health.readiness` was declared | Canonical derives readiness from dimensions; `validate_readiness` rejects contradictions |
| Provisional capabilities had no `side_effects` | Canonical requires `side_effects` + `requires_approval`; side effects without approval are rejected at construction |
| Inspect `capability.schema.json` has no `side_effects` | Mapping: Inspect `risk` → CAC `risk`; `side_effects` added by the manifest with explicit read/write classification |
| Worker `/health` is a flat object | Mapping: Worker `/health` → `infrastructure` evidence; functional/operational remain `unknown` until probed |
| Mission project-understanding is a bespoke object | Mapping: `intent`/`identity`/`unconfirmed_metadata`/`decision` map onto CAC `application`/`permissions`; no schema change to v1 |

## 4. Canonical contract decision

**Selected:** CAC v0.2.0 (`cultivation/schemas/cultivation-app.v0.2.0.schema.json`).

Rationale:

- It is a strict superset of the provisional v0.1.0 description (identity, capabilities, evidence, operations, permissions, source, conformance).
- It adds the five-dimension health model and explicit invocation contracts required by the commission.
- It maps onto every existing contract without replacing them.
- The loader accepts v0.1.0 documents and normalizes them in memory, so no pilot is broken.

**Superseded:** provisional v0.1.0 is retained only as historical evidence in `mission/docs/.../schemas/cultivation-app.schema.json`; it is not a competing standard. All five pilot manifests are now v0.2.0.

## 5. What was not done

- The original ZIP contents were not reconstructed or claimed.
- No existing application interface was changed to fit the contract.
- No new event bus, database, scheduler, model router or authorization system was introduced.
