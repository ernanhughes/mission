# CAC-01 — Pilot adoption report: Mission Control (Python service, coordination layer)

**Date:** 2026-12-04
**Pilot role:** Python service; coordination layer; ALIVE-linked (Living Book)
**Manifest:** `C:\Projects\mission\cultivation-app.json`
**Adapter:** none added to Mission source (static manifest + documented projection only)
**Repository baseline:** `main` / `0603f34` (8 pre-existing dirty documentation entries — preserved)

## 1. What was added

| Artifact | Purpose |
|---|---|
| `cultivation-app.json` | Static CAC v0.1.0 manifest: identity, purpose, four capabilities, read-only operations + governed envelope, health/dependencies, permissions, source revision, conformance |
| This report + `CAC-00-CONTRACT-RECONCILIATION.md` | Documents how the manifest maps onto the existing `mission.harness-project-understanding.v1` surface |

**No Mission source file was modified.** The dirty R1 documentation tree (7 modified + 1 untracked under `docs/architecture/cultivation-harness/`) was not touched; the manifest is a new root file. A read-only `/api/cac` route is deliberately deferred until the R1 tree is committed/clean.

## 2. Capabilities declared

| Capability | Maturity | Operational status | Risk | Evidence |
|---|---|---|---|---|
| `mission-project-understanding` | implemented | source-inspected-only | read-only | `backend/mission_control/api/harness.py` `project_understanding` / `_project_profile`; `backend/tests/test_harness_project_understanding.py` |
| `mission-application-registry` | implemented | source-inspected-only | read-only | `backend/mission_control/api/applications.py` |
| `mission-discovery` | implemented | source-inspected-only | read-only | README (Read-only discovery) |
| `mission-cultivation-applications` | implemented | source-inspected-only | read-only | `backend/mission_control/models.py` `CultivationApplication` / `CultivationAppRepo` |

One governed operation is declared: `mission.work.envelope` (Work Envelope resolution) requiring the HARNESS-02B separate authorization and an active scoped envelope. It is documented, not newly exposed.

## 3. Evidence classification (running vs synthetic vs static)

| Evidence type | What was actually done |
|---|---|
| **Static** | Manifest authored from source + README + architecture docs; schema validated; negative-case tests run |
| **Source-observed** | `/api/harness/project-understanding`, `/api/applications`, discovery, cultivation tables verified by reading source and tests |
| **Running** | **None.** Mission was not restarted or re-deployed; the live endpoint was not probed during this pilot |
| **Synthetic** | Negative-case tests use structural checks + the existing deterministic test evidence (`test_harness_project_understanding.py`) |

**Honest qualification:** `participation_level: 1` (declared). Mission's existing project-understanding endpoint is an observable surface (Level 2 candidate), but this pilot did not add a live CAC endpoint or probe the running service. The manifest is truthful about that boundary.

## 4. Conformance results

- **Schema validation:** PASS (`jsonschema` against `cultivation-app.schema.json`)
- **Negative-case contract tests (5/5 pass):**
  1. unapproved cultivation dispatch — PASS (preflight rejects stale/ambiguous sources, returns no passage text, cannot dispatch; dispatch requires HARNESS-02B)
  2. ambiguous project identity — PASS (basename alias collisions reported; exact registered IDs required)
  3. malformed preflight payload — PASS (`CultivationPreflightRequest` uses `extra=forbid` + `Literal` candidate_id)
  4. missing dependency — PASS (backend refuses to start without `MC_DSN`)
  5. canonical source mutation prohibited — PASS
- **Conformance basis:** `declared` (level 1) — no live CAC endpoint added.

## 5. ALIVE cooperation (preserved, not replaced)

Mission is the first ALIVE-linked pilot: the Living Book reading room uses ALIVE for reading state, annotations, living notes and governed model sessions. The manifest records this under `events.bus` ("ALIVE fabric + PostgreSQL + direct HTTP (loopback only)") and `events.consumes` ("ALIVE events (Living Book)"). **No ALIVE envelope was replaced or modified.** Mission remains the reading surface; ALIVE remains the owner of reading state.

## 6. Compatibility preservation

- No Mission source file modified; no dirty R1 documentation file touched.
- Existing `mission.harness-project-understanding.v1` schema unchanged.
- Existing cultivation tables/migrations unchanged.
- No new public port, no service restart, no deployment.
- HARNESS-02B remains NOT APPROVED; no inference, passage disclosure, canonical manuscript edit, commit or push occurred.

## 7. Rollback path

Delete `C:\Projects\mission\cultivation-app.json` and the CAC documentation files added under `docs/architecture/cultivation-harness/` (CAC-00/CAC-01 reports, schema, test suite). No existing file was modified, so rollback is complete.

## 8. Next steps (separate authorization)

- **Level 2 (observable):** add a read-only `GET /api/cac/describe` serving the manifest-derived profile, or project the manifest into the existing `/api/harness/project-understanding` response. Deferred until the dirty R1 documentation tree is committed/clean; requires source-edit authorization.
- **Level 3 (callable):** expose read-only capability queries; must reuse the existing loopback + request-header security model and must not relax the HARNESS-02B gate.
- **Level 5 (cultivable):** explicitly out of scope; describing an application is not giving it learning or self-improvement.
