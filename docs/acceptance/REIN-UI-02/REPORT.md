# REIN-UI-02 — Acceptance Report

**Commission:** REIN-UI-02 — governed freshness, individual opportunity records, pending action retention, daily queue, dispatch preview.
**Repositories:** `C:\Projects\mission`, `C:\Projects\rein` (read-only refresh runner only).
**Acceptance date:** 2026-12-03
**Live app:** `http://127.0.0.1:8790/rein` (production build served by Mission Control on 8790; schema version 55).
**Age note:** snapshot age is computed live. It was 3 days at acceptance on 2026-12-03; a recheck on 2026-12-04 reports 4 days while the assessment remains historical `2026-11-30`.
**Scope boundary:** no repair, deployment, execution, approval, paid inference, commit, or push was performed. AR-06/Stephanie/editorial files and the Digital Intelligence repository were not touched.

## Outcome

REIN now has:

- a governed **read-only refresh** that runs the documented REIN-10 lane A/F bounded six-repo HEAD observation through the existing scheduler, records a separate observation receipt, and never rewrites or relabels the historical assessment snapshot;
- **individual Inspect records** (545 capabilities / 393 tested-not-demonstrated, 104 opportunities, 80 underutilised candidates) and **15 actual research outcome rows**, with source provenance, dependency/blocker fields, null current-consumer where the source has no consumer map, and existing Praxis proposal references where matched;
- a versioned **pending-only action proposal store** (`rein-action-proposal-v1`) with stable ids, duplicate detection, stale-source flags, persistence across Mission restart, and an authorised pending/deferred/rejected lifecycle;
- a deterministic **140-item daily action queue** across the seven required categories, excluding historical/completed findings and retaining negative results without turning them into repairs;
- an explicit **BLOCKED dispatch preview** with the exact missing contracts for Work envelopes, Worker `/v1/work`, OpenCode, and the non-dispatch manual handoff.

## What was implemented

### 1. Governed read-only refresh

New files:

- `C:\Projects\rein\scripts\readonly_refresh.py` — bounded six-repo runner. It uses `rein.history.schedule.create_job`/`step` (the REIN-10 lane A/F mechanism), validates the workspace/repository names/snapshot contract, records only short git HEADs, and makes no detector, model, inventory, investigation, repair, or target-repository write.
- `backend/mission_control/rein/refresh.py` — Mission-side validation and receipt store.
- `GET /api/rein/refresh` and `POST /api/rein/refresh`.

The refresh contract is deliberately separate from assessment:

| Concept | Live value |
|---|---|
| Displayed assessment snapshot | `2026-11-30`, digest `81f185647eb167d2`, 43 inventoried/profiled repositories |
| Latest successful read-only observation | `2026-12-03`, digest `fd1b15709cbe1e1c`, 6/6 campaign repos, 6 revision changes |
| Campaign coverage | 6 of 43 snapshot repositories = 13.95%; **assessment not re-run** |
| Latest refresh status | `completed`; `assessment_performed=false`, `inventory_refreshed=false`, `models_invoked=false`, `investigations_executed=false`, `repairs_executed=false` |
| Failure behaviour | latest attempt recorded separately; last successful observation kept; old evidence labelled historical, never current |

The refresh receipt lives under `data/rein/` (`rein_refresh.json`, `rein_refresh.previous.json`, `rein_refresh.last_attempt.json`), outside the tracked code tree. The previous success is preserved; the assessment snapshot file is untouched. The UI exposes the latest observation, coverage, revision changes, assessment age, failure state, and the refresh control. The old control's claim that "refreshing re-reads the same source" was replaced with the actual bounded observation behaviour.

### 2. Individual Inspect and research records

New files:

- `backend/mission_control/rein/catalogue.py` — versioned `rein-individual-records-v1`.
- `backend/mission_control/rein/research.py` — versioned `rein-research-records-v1`.
- `GET /api/rein/opportunities`, `GET /api/rein/research`.

Actual live projection:

| Measurement | Actual value |
|---|---|
| Capability records | 545 |
| Tested-not-demonstrated | 393 |
| Opportunity records | 104 |
| Underutilised candidates | 80 |
| Projected individual rows | 652 (545 capabilities + 104 opportunities + 3 actual underutilised-only rows not present in the capability file) |
| Repositories represented | 12 |
| Research outcome rows | 15 |
| Research dispositions | 3 benefit-in-pilot, 1 no-benefit, 5 no-change, 4 pending-assessment, 2 regression |
| Independent verification blocked | 15 |
| Current consumer | `null` on every row; the Inspect source has no consumer mapping, so no value was inferred |

Each row carries repository, id, title, category/status, description, integration gap, evidence references, dependencies, blockers, expected outcome, revision/staleness from the Mission consumer manifest, and matched Praxis proposal references. No row is built from the REIN aggregate counts. The 393 tested-not-demonstrated count is independently derived from the actual capability source and matches the snapshot aggregate. The snapshot still does not expose a discovery-candidate list, so Research shows the 9 aggregate discoveries and only the 15 actual outcome rows, with that limitation visible.

### 3. Minimal action proposal contract

Decision: **a separate versioned store is the smallest legitimate owner for REIN attention/portfolio findings.**

Existing contracts inspected:

| Contract | Why it cannot own a REIN finding |
|---|---|
| `/api/praxis/proposals` | Capability-bound import/approve/execute lifecycle. A REIN attention/portfolio finding has no capability step or accepted capability criterion; importing one invents the binding. |
| `/api/inspect/opportunities/{id}/proposal-draft` | Reads the Inspect consumer snapshot and requires a capability/acceptance draft. It can own an Inspect opportunity, but not REIN attention/portfolio findings; the REIN page shows matched Praxis refs rather than silently importing. |
| `/api/work-envelopes` and `wo_proposals` | Require an existing Work episode/objective and WoFinding. REIN findings have no episode/objective binding; registering one would invent it. |

The new store is deliberately two tables, not a task platform:

- `rein_action_proposals` — `rein-action-proposal-v1`; stable id (`rein-action-<dedupe>`), source kind/id, source snapshot digest/observed/source, repository/revision, source state, category, title, description, evidence, engineering prompt, dependencies, blockers, required permissions, expected outcome, acceptance criteria, status (`pending`/`deferred`/`rejected`), actor/reason/time, created/updated.
- `rein_action_events` — append-only lifecycle history.

It has no approved, queued, running, completed, or executed state. It cannot dispatch. A saved pending action is not approval. Duplicate detection is a deterministic `(source_kind, source_finding_id, snapshot_digest, category)` key; the live duplicate attempt returned `duplicate` and the existing action id.

Why it is minimal: it stores proposal content and lifecycle only; it does not introduce a scheduler, execution adapter, approval authority, repository operation, or model route.

### 4. Daily action queue

New file: `backend/mission_control/rein/queue.py` (`rein-daily-action-queue-v1`), exposed at `GET /api/rein/queue` and rendered at `?view=actions`.

Live queue:

| Bucket | Count |
|---|---:|
| Corrective | 48 |
| Verification | 15 |
| Unresolved investigation | 8 |
| Blocker resolution | 5 |
| Integration opportunity | 42 |
| Research opportunity | 20 |
| Approval requirement | 2 |
| **Current total** | **140** |

Excluded from the default queue: 28 historical attention records, 38 completed/clean/inventoried portfolio records, 0 closed opportunities, and 5 `NO_CHANGE` research outcomes. Retained negative results: 11 (flagged `negative_result=true`, never mapped to `REPAIR`). Stale items: 27. Existing pending actions linked: 1. The queue is deterministic (bucket priority, recorded state/severity bonus, stable id tie-break), filterable by search/category/source/pending, and selectable through the finding drawer.

### 5. Pending retention and lifecycle

The Actions tab now exposes:

- generate action from a queue finding or individual Inspect/research record;
- inspect why/eligibility/evidence/blockers/closure/permissions;
- edit the deterministic prompt;
- copy the prompt;
- save as pending;
- reopen the saved pending record;
- defer/reopen/reject with a named human actor and reason;
- duplicate detection;
- stale-source warning with the exact revision change;
- explicit "not approved" and "no dispatch" status.

Live action: `rein-action-4958b1cea2ee5aab`, source `portfolio:next`, revision `e86c5b3`, snapshot `81f185647eb167d2`, status `pending`, stale `true` because the bounded refresh observed `next@4d971f5` and because the later `2026-12-03` observation post-dates the `2026-11-30` assessment. The action persisted across a verified Mission stop/start. The duplicate attempt returned:

`Already saved as pending: rein-action-4958b1cea2ee5aab.`

The lifecycle was executed live as `pending -> deferred -> pending`; an approval-style status is rejected by the API (`approved` → 422). No repository, command, model, or dispatch call occurred.

### 6. Dispatch preview

`GET /api/rein/dispatch` (`rein-dispatch-preview-v1`) returns **BLOCKED**:

- `dispatch_available=false`, `route=null`, `qualified_dispatch_routes=0`.
- `/api/work-envelopes`: missing an existing Work episode/objective and pre-authorised intent.
- `POST /v1/work`: no REIN action/approval contract, no pending-proposal binding, no repository-scoped acceptance; no approved Mission adapter.
- OpenCode: no Mission-owned launch contract; browser/shell execution prohibited.
- Manual clipboard: available handoff, explicitly `is_dispatch=false`.

No automatic dispatch route was added and no Worker/OpenCode request was made in the live browser sessions.

## Files changed / created

Mission:

- `backend/mission_control/api/rein.py`
- `backend/mission_control/config.py`
- `backend/mission_control/models.py`
- `backend/mission_control/rein/__init__.py`
- `backend/mission_control/rein/actions.py`
- `backend/mission_control/rein/catalogue.py`
- `backend/mission_control/rein/dispatch.py`
- `backend/mission_control/rein/queue.py`
- `backend/mission_control/rein/refresh.py`
- `backend/mission_control/rein/research.py`
- `backend/mission_control/persistence/migrations/055_rein_actions.sql`
- `backend/mission_control/persistence/migrations/055_rein_actions.pg.sql`
- `backend/tests/test_rein_operational.py`
- `backend/tests/test_migrations_and_seed.py`
- `frontend/src/features/rein/rein-model.ts`
- `frontend/src/pages/ReinPage.tsx`
- `frontend/src/styles.css`
- `frontend/src/test/ReinOperational.test.tsx`
- `frontend/.env.local` — corrected `MISSION_CONTROL_PORT` and `MISSION_CONTROL_IDENTITY_PORT` from 8792 to the live 8790 through the existing Vite configuration mechanism (file is git-ignored; no ad-hoc code override).
- `docs/acceptance/REIN-UI-02/` — this report, receipts, screenshots, logs.

REIN:

- `scripts/readonly_refresh.py` — documented bounded read-only refresh runner.

No AR-06/Stephanie/editorial file was modified. No commit or push was made.

## Verification commands and actual results

Run in `C:\Projects\mission\frontend`:

| Check | Command | Actual result |
|---|---|---|
| Focused REIN frontend tests | `npx vitest run src/test/ReinPage.test.tsx src/test/ReinOperational.test.tsx` | **2 files passed; 20/20 tests passed** (10 preserved + 10 added) |
| Production build | `npm run build` | **success**, 0.92 s, only the pre-existing chunk-size warning |
| Full frontend suite | `npm test -- --reporter=dot` | **3 failed files / 38 passed files (41); 7 failed / 252 passed tests (259)** |
| Full-suite diagnosis | `npx vitest run src/test/LivingBookPage.test.tsx` | **1 file passed; 4/4 tests passed** — the single full-run timeout is unrelated and flaky in isolation |
| Pre-existing unrelated files | `npx vitest run src/test/Publishing.test.tsx src/test/StephaniePanel.test.tsx` | 2 files failed; 6 failed / 9 passed — same Publishing (3) and Stephanie (3) failures recorded in the REIN-UI-01 baseline |
| Isolated earlier timeout check | `npx vitest run src/test/InspectPage.test.tsx src/test/LivingBookPage.test.tsx` | 2 files passed; 10/10 tests passed (an earlier full run had also timed out Inspect; it passes alone) |

Run in `C:\Projects\mission`:

| Check | Command | Actual result |
|---|---|---|
| Focused backend tests | `.venv\Scripts\python.exe -m pytest backend/tests/test_rein_operational.py backend/tests/test_migrations_and_seed.py -q` | **12/12 passed** |
| Ruff on changed backend files | `.venv\Scripts\python.exe -m ruff check backend/mission_control/api/rein.py backend/mission_control/config.py backend/mission_control/models.py backend/mission_control/rein backend/tests/test_rein_operational.py backend/tests/test_migrations_and_seed.py` | **All checks passed** |
| Live health | `GET http://127.0.0.1:8790/api/health` | `status=ok`, `database=ok`, `schema_version=55` |

The full-suite failures are not in REIN. The six Publishing/Stephanie failures reproduce in isolation and were present before this commission. The zero or one isolated timeout is consistent with the earlier REIN-UI-01 observation of flaky Inspect/LivingBook page timeouts under the concurrent suite; the same files pass when run alone. No unrelated Publishing/Stephanie/Inspect/LivingBook/ReviewStudio code was changed.

## Live acceptance walkthrough

1. Opened `http://127.0.0.1:8790/rein`. The assessment snapshot remained `2026-11-30` / `81f185647eb167d2` / 3 days old; the header separately showed the last read-only observation `2026-12-03`, 6/6 campaign repos observed, 43 snapshot repos covered, and 6 revision changes.
2. Clicked **Refresh evidence**. The POST ran the bounded six-repo scheduler observation and returned `completed`; the UI showed `Refresh requested 11:43:24 PM` and kept the assessment labelled historical. The receipt is `final-refresh.json`; the previous success is `refresh-previous.json`.
3. Opened **Attention**, inspected a real blocked attention record, and preserved its exact state/evidence.
4. Opened **Actions**, selected `next — methodological defect` from the real portfolio queue, generated the deterministic prompt, edited it, and saved it as pending. The save receipt is `action-saved-message.txt`.
5. Reloaded and inspected the pending record: it showed `STALE EVIDENCE` with `Repository revision changed (e86c5b3 -> 4d971f5)` and `A later read-only observation (2026-12-03) exists than the source assessment (2026-11-30)`, plus `Not approved. No dispatch or execution route.`
6. Attempted duplicate generation from the same source/digest/category. The UI reported `Already saved as pending: rein-action-4958b1cea2ee5aab.` (`action-duplicate-message.txt`).
7. Demonstrated the authorised local lifecycle live: `pending -> deferred` (`action-defer-message.txt`) and `deferred -> pending` (`action-reopen-message.txt`). No execution occurred.
8. Opened **Dispatch preview**: `BLOCKED`; the four inspected routes and missing contracts are in `dispatch-preview.txt`.
9. Opened **Opportunities** and **Research**: 545 capability records, 393 tested-not-demonstrated, 104 opportunities, 80 underutilised candidates, 15 actual research outcomes. The first opportunity detail explicitly showed `Current consumer: Not recorded by the Inspect source`.
10. Stopped and restarted Mission. The pending record and its stale reason were still present (`after-restart-persistence.png`; `actions-after-lifecycle.json`).
11. Final browser checks: zero console errors, no mobile horizontal overflow at 390 px, and no POST to Worker/dispatch.

### Live API receipt commands

The production UI and the receipts were checked against the live Mission process on 8790:

```powershell
GET  /api/health
GET  /api/rein/status
GET  /api/rein/refresh
POST /api/rein/refresh
GET  /api/rein/opportunities?limit=600
GET  /api/rein/research
GET  /api/rein/queue
GET  /api/rein/actions
PATCH /api/rein/actions/rein-action-4958b1cea2ee5aab
GET  /api/rein/dispatch
```

The `PATCH` above was exercised for `deferred` and then `pending`; the API rejected `approved` with 422. No `POST /v1/work`, OpenCode session, repository command, repair, deployment, or model call was made from the UI or the acceptance harness.

## Checklist

| Area | Status |
|---|---|
| Preserved nine-section REIN dashboard, URL tabs, loading/error/empty states, read-only language | **IMPLEMENTED · TEST VERIFIED · LIVE VERIFIED** |
| Visual design and responsive layout | **LIVE VERIFIED** at 1600 px and 390 px; no horizontal overflow |
| Fresh read-only evidence / refresh control / coverage / status / error / previous-success preservation | **IMPLEMENTED · TEST VERIFIED · LIVE VERIFIED** (success path); failure path **TEST VERIFIED** |
| Old evidence never presented as current | **TEST VERIFIED · LIVE VERIFIED** (assessment remains 2026-11-30 after 2026-12-03 observation; failure keeps previous success) |
| Individual capability/opportunity records with provenance, evidence, dependencies, status | **IMPLEMENTED · TEST VERIFIED · LIVE VERIFIED** (652 projected rows; 393 tested-not-demonstrated) |
| Individual research outcomes only where actual records exist | **IMPLEMENTED · TEST VERIFIED · LIVE VERIFIED** (15 rows; 9 aggregate discoveries not expanded) |
| Pending-only action contract / stable id / source digest / revision / category / prompt / criteria | **IMPLEMENTED · TEST VERIFIED · LIVE VERIFIED** |
| Generate, inspect, edit, copy, save, reopen, defer/reject, duplicate detection, stale source | **IMPLEMENTED · TEST VERIFIED · LIVE VERIFIED** |
| Pending persistence across Mission restart | **LIVE VERIFIED** |
| Pending is not approval; approval-style status refused | **TEST VERIFIED · LIVE VERIFIED** |
| Daily queue categories, deterministic priority, historical exclusion, negative preservation, filtering/selection | **IMPLEMENTED · TEST VERIFIED · LIVE VERIFIED** (140 current findings; 11 negative; 71 historical/completed excluded) |
| Dispatch route inspection and explicit blocked status | **IMPLEMENTED · TEST VERIFIED · LIVE VERIFIED** |
| No automatic repair/deployment/execution, no model calls in retention/refresh, no browser shell execution | **TEST VERIFIED · LIVE VERIFIED** (0 forbidden POSTs; refresh flags all false) |
| Focused tests / production build | **20/20 frontend, 12/12 backend; build success** |
| Full-suite unrelated failures | **recorded separately; not caused by REIN** |

## Screenshots and receipts

Key screenshots:

- `before-rein.png` — pre-change live page.
- `after-overview.png` — final overview with assessment/observation separation.
- `after-refresh.png` — refresh control result.
- `after-attention.png`, `after-attention-detail.png` — attention inspection.
- `after-actions-queue.png` — 140-item daily queue and blocked dispatch card.
- `after-action-prompt.png` — generated/edited prompt.
- `after-action-saved.png` — saved pending action.
- `after-pending-stale.png` — stale evidence after bounded observation.
- `after-action-duplicate.png` — duplicate detection.
- `after-dispatch-blocked.png` — blocked route preview.
- `after-opportunities.png`, `after-opportunity-detail.png` — individual records/provenance.
- `after-research.png` — 15 actual research outcomes.
- `after-restart-persistence.png` — pending record after Mission restart.
- `after-action-deferred.png`, `after-action-reopened.png` — lifecycle.
- `after-actions-mobile.png` — 390 px responsive queue.

Receipts/logs:

- `ACCEPTANCE.json` — machine-readable summary.
- `final-status.json`, `final-refresh.json`, `final-opportunities.json`, `final-research.json`, `final-queue.json`, `final-actions.json`, `final-dispatch.json`.
- `refresh-before.json`, `refresh-after.json`, `refresh-previous.json`.
- `action-prompt-generated.txt`, `action-saved-message.txt`, `action-duplicate-message.txt`, `action-defer-message.txt`, `action-reopen-message.txt`, `actions-after-lifecycle.json`, `pending-list.txt`, `dispatch-preview.txt`.
- `focused-frontend-tests.log`, `focused-backend-tests.log`, `final-build.log`, `full-frontend-tests.log`, `isolated-timeout-rerun.log`, `pre-existing-unrelated.log`, `final-console-errors.json`, `live-browser-requests.json`.

## Honest limitations

- **Refresh is observation, not assessment.** It re-observes 6/43 repository HEADs through the qualified read-only scheduler. It does not regenerate the assessment, attention, workflows, or portfolio verdicts. The UI says this explicitly; the displayed assessment remains historical.
- **Current consumer is null.** The Inspect ecosystem output does not record which consumer uses a capability. The UI/report show `Not recorded by the Inspect source` and do not infer a consumer from repository names.
- **Individual discovery list absent.** Only the actual 15 research outcome rows are exposed; the snapshot's 9 discovery count is not expanded into invented rows.
- **No dispatch.** The only safe handoff is copying the prompt outside Mission Control. The preview is BLOCKED, not a hidden execution path.
- **No approval.** Pending actions cannot be approved from this store. Approval/execution would require a separate authorised contract, which this commission deliberately did not invent.
- **Full suite has unrelated failures.** The 6 Publishing/Stephanie failures reproduce in isolation and predate this work; the occasional LivingBook timeout passes 4/4 in isolation. They are recorded, not rewritten.
- **Refresh failure is unit-tested, not forced against the live runner.** The live success path was exercised; failure preservation was verified by tests that make the runner raise/invalid-activation and assert the last successful receipt remains. Deliberately breaking the live runner was not necessary and would have added operational risk.

## Parent verification and correction (2026-12-03)

The parent independently re-ran `npx vitest run src/test/ReinPage.test.tsx src/test/ReinOperational.test.tsx`
(**20/20 passed**), the focused backend tests (**12/12 passed**), and the production build
(**success, 1.01 s**). The live action `rein-action-4958b1cea2ee5aab` remains pending, not approved,
and not dispatchable.

One wording defect was found after the acceptance run: the saved action's generated prompt still
carried the old line “Pending proposal retention: BLOCKED - no qualified REIN action store
contract”, even though retention is now available. `buildEngineeringPrompt` in
`frontend/src/features/rein/rein-model.ts` was corrected to say “Save as a pending REIN action
proposal when explicitly requested. Pending is not approval and has no dispatch route.”, and the
focused test now asserts the corrected text. The previously saved live action retains the old line
as historical evidence; its status, approval fields and dispatch state are correct. New prompts use
the corrected text.

## Remaining blockers

1. A governed dispatch/approval contract for REIN pending actions does not exist. The preview remains BLOCKED.
2. The refreshed observation covers 6/43 repositories. The remaining 37 require a separately documented, bounded campaign before any "current portfolio" claim can be made.
3. Inspect does not expose a consumer map or per-capability revision; null current-consumer and manifest-derived revision/staleness remain explicit limitations.
4. No individual discovery-candidate source is exposed; only outcome records are available.
5. Full-suite Publishing/Stephanie failures and periodic page timeouts remain unrelated baseline issues.
