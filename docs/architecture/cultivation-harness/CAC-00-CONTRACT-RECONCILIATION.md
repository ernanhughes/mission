# CAC-00-CONTRACT-RECONCILIATION — Cultivation Application Contract vs existing Mission/ALIVE/Worker contracts

**Inventory date:** 2026-12-04
**Purpose:** Reconcile the proposed CAC `cultivation-app.json` contract with existing Mission, ALIVE and Worker contracts so applications map rather than replace. No incompatible definitions were introduced before this review; all mappings below are additive.

## 1. Existing contracts surveyed

| Contract | Location | Surface | Status |
|---|---|---|---|
| `mission.harness-project-understanding.v1` | `C:\Projects\mission\backend\mission_control\api\harness.py` (`/api/harness/project-understanding`) | Three-project projection (mission, worker, harness): identity, intent (SoftwareCharter or owner-confirmed book purpose), repositories, cultivation gate (preflight_only / blocked), candidate-only effects | Implemented; source-only routes not loaded in production |
| Worker contracts | `C:\Projects\worker\src/` | `worker.work-request.v1`, `worker.work-result.v1`; `GET /health`, `GET /health/transport`, `POST /v1/work`, `GET /v1/work/:id`; Context Viewer `context-viewer-contract-v1` | Implemented; default bind 127.0.0.1:7317 |
| ALIVE event fabric | `C:\Projects\alive\alive/` | `event_type` payloads (STARTED, PREPARED, FINISHED, REQUESTED, SELECTED, LINK, ATTACHED, SAVED, DELETED); durable PostgreSQL event log; PUB/SUB may drop | Implemented; local owner model |
| Mission application registry | `C:\Projects\mission\backend\mission_control/api/applications.py` | `/api/applications` CRUD, launch definitions, health observations | Implemented; user-editable registry stored in PostgreSQL |
| Cultivation applications | `C:\Projects\mission\backend\mission_control/models.py` | `cultivation_applications` / `cultivation_app_repos` tables (id, name, description, lifecycle_stage, release_evidence, notes) | Implemented; GitHub-sourced inventory (MC-CULTIVATION-APPS-01) |
| Inspect capability artifact | `C:\Projects\inspect/schemas/capability.schema.json` | `capabilities.json` per repository: id, name, description, maturity, operational_status, accessibility, risk, evidence, limitations | Implemented; deterministic |
| SoftwareCharter | Mission `orm.SoftwareCharter` | Confirmed purpose + constraints + acceptance + non-goals per project | Authoritative purpose source for applications |

## 2. Mapping: CAC fields → existing contracts

| CAC `cultivation-app.json` field | Existing contract equivalent | Mapping notes |
|---|---|---|
| `application.id` | Mission project id / CultivationApplication.id | Reuse stable id; lowercase slug pattern `^[a-z0-9][a-z0-9-_]*$` |
| `application.name` | Mission project name / CultivationApplication.name | Display name only, not a key |
| `application.version` | pyproject `version` / package.json `version` | From the application's own packaging |
| `application.kind` / `category` | MC01 classification (service/cli/library/…) | Additive classification axis |
| `application.purpose` + `purpose_authority` | SoftwareCharter.purpose (confirmed) or owner confirmation; fallback `unverified`/`unknown` | Prefer confirmed charter; never promote descriptive metadata to owner intent |
| `application.owner` | Mission project ownership / data owner | Application owns its data and state transitions |
| `capabilities[].id/name/description` | Inspect capability.id / Mission CultivationApplication release_evidence | One meaningful operation per capability |
| `capabilities[].maturity` | Inspect maturity enum | Implemented/partial/experimental/deprecated/planned/unknown |
| `capabilities[].operational_status` | Inspect operational_status enum | source-inspected-only is strongest claim without live run |
| `capabilities[].risk` | Inspect risk enum | Highest side-effect class |
| `capabilities[].evidence` | Inspect evidence[] (source/test/live-demo/docs-only/inference/planned) | At least one entry or unverified_reason |
| `interfaces.entrypoints` | Mission launch definitions; Worker `/health`, `/v1/work`; Writer CLI | CLI / http / manifest entrypoints |
| `health.readiness` + `readiness_observed_at` / `_revision` / `_expires_at` | Mission health observations (source, timestamp, freshness) | Must carry source/time/revision/expiry; stale after expiry |
| `health.dependencies` | Mission / Worker dependency accounting | Database, service, model_route, event_bus |
| `operations.read_only` | Worker `POST /v1/work` (read-only profiles); Writer `GET /api/metadata/contract` | Typed input/output schema; side_effects class |
| `operations.governed` | Mission Work Outcome authorization / envelope | Requires separate approval; fail-closed |
| `permissions.allowed_effects` | Mission project-understanding `decision.allowed_effects` (e.g. `read_only_profile`, `candidate_artifact`) | Reuse effect vocabulary |
| `permissions.canonical_source_mutation` | Mission `canonical_source_mutation: false` | Never mutate canonical manuscript/source |
| `events.emits` / `events.consumes` / `events.bus` | ALIVE event fabric + PostgreSQL | Map onto ALIVE; do not replace envelope |
| `source.revision` / `branch` / `dirty` / `observed_at` | `git status` / `git rev-parse` | Read-only git observation |
| `conformance.level_claim` / `qualification_basis` | CAC participation levels 0–5 | Declared / observed / qualified / synthetic / blocked |

## 3. What CAC adds that does not exist today

| Gap | Existing state | CAC addition |
|---|---|---|
| Standard manifest location | No `cultivation-app.json` anywhere | `cultivation-app.json` at repository root |
| Single schema across languages | Mission (Python), Worker (TS), Inspect (JSON schema) each have own shapes | `cultivation-app.schema.json` (draft-07) |
| Readiness with expiry/freshness | Mission health observations exist; Worker `/health` has no explicit expiry | `readiness_expires_at` + `readiness_revision` |
| Declared vs observed vs qualified distinction | Blended in places | `conformance.qualification_basis` + evidence kinds |
| Negative-case contract tests | Focused deterministic tests exist per-repo but no cross-app CAC suite | Negative-case suite (unapproved call, ambiguous retry, malformed input, missing dependency) |
| Level 0–5 participation tracking | Mission `cultivation_applications.lifecycle_stage` (idea/…/released) | `conformance.level_claim` 0–5 mapped to lifecycle stages |

## 4. Incompatible definitions (recorded before any contract change)

None identified. The CAC contract is deliberately a **superset description** that maps onto existing fields:

- Mission's `project-understanding.v1` already distinguishes declared metadata (`unconfirmed_metadata.authority = descriptive_metadata_not_owner_intent`) from confirmed intent (SoftwareCharter / owner confirmation) — CAC `purpose_authority` reuses this distinction.
- Worker's health and work contracts are already versioned and loopback-only — CAC does not add a new port or daemon.
- ALIVE's event fabric is durable-log + possibly-dropping pub/sub — CAC `events` references it without assuming reliable pub/sub delivery.
- Mission's cultivation applications tables already track lifecycle — CAC `conformance.level_claim` maps to lifecycle stages, additive only.

**No existing contract is replaced or modified by this inventory.** The schema and manifests are new additive artifacts.

## 5. How pilots map (Phase 1)

| Pilot | Existing contract to preserve | CAC additive |
|---|---|---|
| rein | `rein.cli:main` commands (inventory/scan/cases/investigate/qualify/report); read-only target repos | `cultivation-app.json` + read-only `describe`/`health`/`status`/`capabilities` adapter functions (no CLI changes) |
| worker | `GET /health`, `POST /v1/work`, work-request/result v1 contracts; 127.0.0.1:7317 | `cultivation-app.json` + TypeScript interface implementing CAC read-only surface on existing port |
| mission | `/api/harness/project-understanding` (v1); cultivation applications tables; ALIVE Living Book link | `cultivation-app.json` + projection mapping into existing application registry (no new port; no changes to dirty R1 files) |

## 6. Conformance decision

| Decision | Rationale |
|---|---|
| Manifest at repo root | Standard discovery location; zero runtime cost |
| Schema draft-07 | Matches Inspect's existing schema convention |
| No new public port | Reuse existing entrypoints; no uncontrolled daemons |
| Read-only by default | `operations.read_only` requires no approval; `governed` requires separate authorization |
| Fail-closed | Unapproved/ambiguous calls fail closed (Worker/Mission precedent) |
| Source/revision/expiry on health | Prevents stale observation being mistaken for current state (Mission health-observations precedent) |
