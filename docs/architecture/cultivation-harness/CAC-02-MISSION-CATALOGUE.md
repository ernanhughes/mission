# CAC-02 — Mission catalogue projection (read-only, documented)

**Date:** 2026-12-04
**Status:** Documented projection + read-only query prover. **No Mission source modified** (dirty R1 documentation tree preserved); a live `/api/cac` surface is deferred to a separately authorized follow-up.

> **Superseded in part:** the v0.2.0 catalogue (`cac_catalogue.py`) now supports five-dimension health and the additional queries `available`, `degraded`, `stale`, `capability`, `qualified`, `blockers`, `lacking-evidence`. See `CAC-03-MISSION-INTEGRATION-DESIGN.md` for the current projection design.
**Tool:** `cac_catalogue.py` (same folder) — reads `CAC-00-INVENTORY.json` and any discovered `cultivation-app.json` manifests; never writes, starts a service or calls a model.

## 1. Projection design (no competing database)

The CAC catalogue is a **read-only projection**, not a new global store:

```
cultivation-app.json (per repo)
        │  read-only
        ▼
cac_catalogue.py  ──►  capability / health / consumer views
        │  projection (future)
        ▼
Mission /api/harness/project-understanding  (existing surface)
Mission application registry + cultivation_app_repos (existing tables)
```

Rules preserved:

- App-owned private domain objects stay in the app. CAC carries only identity, capability descriptions, public contract shapes and observation metadata.
- Canonical Check/REIN/Writer state is **not duplicated**; the catalogue references it and labels freshness.
- Per-capability `qualification` is `declared`, `observed`, `qualified`, `synthetic`, `unavailable` or `blocked`.
- Each capability carries an evidence kind (`source`, `test`, `live-demo`, `docs-only`, `inference`, `planned`, `manifest`) and the app's `source.revision`/`observed_at`.
- Deep links are derived from interface entrypoints (`health_path`, `url`) and repository paths; no secret payloads.

## 2. Required queries (proved)

The catalogue tool answers the three Phase 2 queries. Outputs below are from the actual run on 2026-12-04.

### Q1 — “Which apps can inspect and evaluate a manuscript, and what is currently safe to call?”

Command: `python cac_catalogue.py query manuscript`

**Primary inspection / evaluation matches:**

| App | Qualification | Safe read-only operations | Governed operations |
|---|---|---|---|
| mission | declared | `mission-project-understanding`, `mission.cultivation.preflight`, `mission.application.read` | `mission.work.envelope` (HARNESS-02B) |
| writer | observed | (no CAC manifest yet; existing read-only reports/findings) | none declared |
| workbench | observed | (no CAC manifest yet; read-only editing/decisions) | author apply is separate |
| alive | observed | (no CAC manifest yet; read-only Living Book state) | model sessions governed |
| dynamic | declared | (library; qualification suite) | none |

**Adjacent manuscript tooling (does not inspect/evaluate quality):** bookbuilder (publishing), fine-tuning (the book itself), hugo-bookkit (theme), improve (impact analysis), reader (narration), translator (translation).

**Answer discipline:** “safe to call” is limited to read-only operations. No manuscript-evaluation capability was invoked. `writer`/`workbench`/`alive` are `observed` but have no CAC manifest yet, so their CAC operation lists are empty — the catalogue says so rather than inventing operations.

### Q2 — “Which apps are not functioning, and what evidence supports the diagnosis?”

Command: `python cac_catalogue.py query not-functioning`

| App | Readiness | Qualification | Problems (evidence) |
|---|---|---|---|
| mission | ready | declared | 8 pre-existing dirty R1 docs (preserved); source-only HARNESS routes not deployed |
| worker | ready | observed | route/quota/admissibility unknown; live `/health` not probed |
| rein | ready | observed | no live HTTP status surface; 1 untracked script (preserved) |
| inspect | unknown | observed | 2 untracked files (preserved) |
| worker-smoke | unknown | unavailable | 1 untracked answer (preserved) |

**Answer discipline:** `unknown` remains distinct from `working`. Absence of a manifest does not prove health. No live probe was performed during this read-only inventory; the diagnosis is source-observed plus git status.

### Q3 — “Where is `check` or `rein` consumed, and which live capability can be used without approval?”

Commands: `python cac_catalogue.py query consumers --app check` and `--app rein`

**check:**
- Consumer: **mission** — CHECK-05 read-only PostgreSQL ledger (`mission/docs/CHECK-05-RESULTS.md`, `backend/mission_control/api/check.py`).
- Safe without approval: read-only status/findings/repairs/history queries.
- Check remains the execution engine, ledger owner and repair authority; Mission never applies repairs or edits finding status.

**rein:**
- Consumer: **mission** — REIN-UI-03 portfolio/capability evidence and AR-06 engineering inputs (`34-REIN-AR06-ENGINEERING-INPUTS.md`).
- Safe without approval: read-only evidence reference; no dispatch of pending actions.
- Safe read-only operation from the REIN manifest: `rein.inventory`.

**Answer discipline:** consumer edges are source-documented evidence, not a runtime dependency graph. No consumer edge authorizes a write.

## 3. Per-capability qualification, freshness and authority

| Field | Source | Example |
|---|---|---|
| `qualification` | manifest `conformance.qualification_basis` + readiness | `observed` (worker), `declared` (mission), `unavailable` (no manifest, Tier 0) |
| freshness | `health.readiness_observed_at` / `readiness_expires_at` / `readiness_revision` | 2026-12-04 observation, expires 2026-12-11, revision `e1f5e54` |
| authority | `application.purpose_authority` | `readme` (pilots); SoftwareCharter/owner confirmation used where available |
| evidence | `capabilities[].evidence[].kind` | `source`, `test`, `manifest`; no `live-demo` claimed |
| side effects | `capabilities[].risk` + `permissions` | `read-only`; `canonical_source_mutation: false` |
| deep link | `interfaces.entrypoints[]` | `http://127.0.0.1:7317/health`, `http://127.0.0.1:8790/api/health` |

## 4. What is deferred (requires separate authorization)

1. **Live Mission surface** — add `GET /api/cac/describe` or project manifests into `/api/harness/project-understanding`. Deferred until the dirty R1 documentation tree is committed/clean and a source-edit authorization exists.
2. **Catalogue persistence** — if Mission later stores manifest-derived catalogue rows, they must be additive projections linked to `cultivation_app_repos`, never duplicate canonical app state.
3. **Level 3 callable** — Mission invoking a read-only CAC operation. Not authorized.
4. **Level 4–5** — governed actions, outcome evaluation and retained learning. Not authorized; describing an application is not giving it learning or self-improvement.

## 5. Coupling to the existing project-understanding contract

Mission's existing `mission.harness-project-understanding.v1` already distinguishes:

- confirmed intent (SoftwareCharter / owner-confirmed book purpose) from descriptive metadata (`unconfirmed_metadata.authority = descriptive_metadata_not_owner_intent`);
- observed repository state (HEAD/branch/dirty) from human intent;
- a candidate-only cultivation gate with `allowed_effects: ["candidate_artifact"]` and `canonical_source_mutation: false`.

The CAC manifest maps onto that shape (see `CAC-00-CONTRACT-RECONCILIATION.md` §2). The projection can therefore be implemented without changing the v1 schema: add a `cac` block per profile carrying `participation_level`, `manifest_revision`, `capabilities[]`, `health.qualification` and `freshness`.

## 6. Known limitations

- Only three repos currently have manifests (rein, worker, mission). The catalogue labels the rest `observed`/`declared`/`unavailable` from the inventory, not from CAC manifests.
- No live probe was made; health values are source-proven declarations with an explicit `not live-probed` note.
- Consumer edges are hand-recorded from programme docs; they are not a runtime dependency graph and must be re-verified before any action depends on them.
