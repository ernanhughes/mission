# REIN-UI-03 — coverage, consumer evidence, discoveries, and governed actions

**Commission:** REIN-UI-03 — data/evidence improvement, not a GUI redesign.
**Date:** 2026-12-04
**Live app:** `http://127.0.0.1:8790/rein` (Mission Control, schema 55)
**Repositories:** `C:\Projects\mission`, `C:\Projects\rein`, `C:\Projects\inspect`, `C:\Projects\next`
**Scope boundary:** read-only assessment and pending retention only. No repair, dispatch, deployment, approval bypass, paid inference, purchase, commit, or push. AR-06/Stephanie/editorial files were not modified.

## Outcome

- Portfolio observation expanded from **6/43** to **43/43** through **4 sequential scheduler batches** (12 repositories per job). The assessment remained historical at **2026-11-30 / `81f185647eb167d2`**; it was not re-run or relabelled.
- Accurate coverage is now explicit: **43 inventoried, 43 profiled, 43 observed, 6 deep assessed, 0 assessed at the current revision, 0 independently verified**.
- A deterministic capability consumer map covers **545 capabilities**: **11 capabilities / 12 observed consumer edges**, **291 capabilities with an Inspect usage record**, **534 with no observed cross-repository consumer**, and **6 evidence-backed integration opportunities**.
- Research now exposes **9 actual individual discovery rows** in addition to **15 actual outcome rows**, instead of claiming only aggregate counts.
- The existing pending-only action store was reused. A capability integration action was saved, deduplicated, shown stale, and persisted across two Mission restarts. The original `rein-action-4958b1cea2ee5aab` and its 3-event history were preserved.
- No dispatch or execution route exists. The dispatch preview remains **BLOCKED**.

## 1. Baseline verification

Read live before changes:

| Item | Actual value |
|---|---|
| Health | `status=ok`, `database=ok`, `schema_version=55` |
| Assessment | `2026-11-30`, digest `81f185647eb167d2`, 43 repositories |
| Latest prior observation | `2026-12-03`, digest `fd1b15709cbe1e1c`, 6/6 campaign repos, 6 revision changes |
| Observed coverage | 6/43 = 13.95% |
| Pending action | `rein-action-4958b1cea2ee5aab`, `pending`, stale, not approved, not dispatchable |
| Pending event history | 3 events (created, deferred, reopened) |
| AR-06/Praxis proposal set | 16 proposal keys/statuses; not touched |

Receipts: `baseline-health.json`, `baseline-status.json`, `baseline-refresh.json`, `baseline-actions.json`, `baseline-portfolio.json`, `baseline-queue.json`, `baseline-opportunities.json`, `baseline-research.json`.

## 2. Coverage expansion

### Why only six were refreshed

The Mission refresh path hard-coded `CAMPAIGN_REPOS = (next, writer, translator, alive, stephanie, bookbuilder)`. The scheduler itself caps one job at 12 repositories, but it was never asked for the other snapshot repositories. This was an **implementation/configuration defect in the refresh campaign**, not an absence of repositories. All 43 snapshot repositories exist, are git repositories, and were accessible on 2026-12-04.

### What changed

`C:\Projects\rein\scripts\readonly_refresh.py` now:

- accepts the full snapshot portfolio (`--repos all` or an explicit list up to 64);
- validates every repository path and records unavailable/non-git entries explicitly;
- runs sequential scheduler jobs with a hard batch size of 12;
- records all batches, per-repository heads, revision changes, and explicit forbidden-operation flags;
- never runs inventory, assessment, detectors, models, investigations, or repairs.

Mission `refresh.py` now derives the repository list from the snapshot instead of the six-repo constant, invokes the batched runner, and validates the merged receipt.

### Before / after

| Gate | Before | After |
|---|---:|---:|
| Inventoried | 43/43 | 43/43 |
| Profiled | 43/43 | 43/43 |
| Observed (read-only HEAD) | **6/43 (13.95%)** | **43/43 (100%)** |
| Deep assessed (snapshot revision) | 6/43 (13.95%) | 6/43 (13.95%) |
| Assessed at current revision | 0/43 | 0/43 |
| Independently verified | 0/43 | 0/43 |
| Survey/inventory only | 37/43 | 37/43 |

The first authorised live refresh on 2026-12-04 completed **43/43** in **4 batches**, with **0 failures** and **26 revision changes**. The displayed assessment stayed `2026-11-30`, digest `81f185647eb167d2`. Receipts: `live-refresh-post.json`, `live-coverage.json`, `final-refresh.json`.

### Per-repository blocker matrix

Legend: **Obs** = current HEAD observed; **Ass** = deep assessment exists at the snapshot revision; **Cur** = assessment covers the current revision; **Ver** = independently verified. Y/N only; no score is inferred.

| Repository | Verdict | Depth | Current HEAD | Obs | Ass | Cur | Ver | Primary blocker |
|---|---|---|---|---:|---|---|---|---|---|
| ai | inventoried | survey | 6a559a9 | Y | N | N | N | missing_instrument |
| aitest | inventoried | survey | 433888b | Y | N | N | N | missing_instrument |
| alive | original_justified-caveated | deep | 3e78eb52 | Y | Y | N | N | configuration |
| bookbuilder | unresolved+gap | deep | c243eb1 | Y | Y | N | N | missing_evidence |
| capsule | inventoried | survey | 82a4669 | Y | N | N | N | missing_instrument |
| clearport | inventoried | survey | 231bcbe | Y | N | N | N | missing_evidence |
| clipper-ai | inventoried | survey | e322374 | Y | N | N | N | missing_evidence |
| cocoder | inventoried | survey | ee56056 | Y | N | N | N | missing_instrument |
| codeai | inventoried | survey | 2571fde | Y | N | N | N | missing_instrument |
| cortex | inventoried | survey | 54fa194 | Y | N | N | N | missing_evidence |
| dynamic | inventoried | survey | 4eb437b | Y | N | N | N | missing_instrument |
| evidence-repair | inventoried | survey | 2b80cfa | Y | N | N | N | missing_evidence |
| fine-tuning | inventoried | survey | 13aab7e | Y | N | N | N | missing_evidence |
| hugo-bookkit | inventoried | survey | c64dcc0 | Y | N | N | N | missing_evidence |
| improve | inventoried | survey | 745d0ca | Y | N | N | N | missing_instrument |
| inspect | inventoried | survey | b880993 | Y | N | N | N | missing_instrument |
| llm-capture | inventoried | survey | 3fb7958 | Y | N | N | N | missing_evidence |
| mission | inventoried | survey | 9070595 | Y | N | N | N | missing_instrument |
| movies | inventoried | survey | 67aa16f | Y | N | N | N | missing_instrument |
| music | inventoried | survey | d35a8f8 | Y | N | N | N | missing_evidence |
| next | methodological_defect | deep | 4d971f5 | Y | Y | N | N | configuration |
| possibility | inventoried | survey | c9cc3ff | Y | N | N | N | missing_evidence |
| praxis | inventoried | survey | cc79961 | Y | N | N | N | missing_instrument |
| progress | inventoried | survey | a0a2292 | Y | N | N | N | missing_evidence |
| reader | inventoried | survey | 229c00f | Y | N | N | N | missing_evidence |
| rein | inventoried | survey | 0d37eab | Y | N | N | N | missing_instrument |
| sidecar | inventoried | survey | abaa139 | Y | N | N | N | missing_instrument |
| smarter | inventoried | survey | 6499d6f | Y | N | N | N | missing_evidence |
| spec-gap-experiment | inventoried | survey | 9ddc615 | Y | N | N | N | missing_instrument |
| stephanie | unresolved | deep | bf5d2cf2 | Y | Y | N | N | activation_restriction |
| steward | inventoried | survey | 20565d0 | Y | N | N | N | missing_evidence |
| tmy | inventoried | survey | 81b477f | Y | N | N | N | missing_instrument |
| translator | confirmed_clean | deep | d714a20 | Y | Y | N | N | configuration |
| verity | inventoried | survey | 3f05060 | Y | N | N | N | missing_evidence |
| video | inventoried | survey | 04ab03b | Y | N | N | N | missing_instrument |
| work | inventoried | survey | 99f555f | Y | N | N | N | missing_instrument |
| workbench | inventoried | survey | 9fe6386 | Y | N | N | N | missing_instrument |
| worker | inventoried | survey | b588d80 | Y | N | N | N | missing_instrument |
| worker-smoke | inventoried | survey | ccde888 | Y | N | N | N | missing_evidence |
| writer | original_justified+blocked | deep | 47f6f647d | Y | Y | N | N | missing_evidence |
| youtube-videos | inventoried | survey | 52582b0 | Y | N | N | N | missing_instrument |
| zeromodel | inventoried | survey | 282e921 | Y | N | N | N | missing_instrument |
| zeromodel-demos | inventoried | survey | 2c73e79 | Y | N | N | N | missing_evidence |

Machine-readable matrix: `coverage-matrix.csv`; raw API receipt: `final-coverage.json`.

### Blocker counts (assessment blocker, after observation)

| Blocker | Count | Meaning |
|---|---:|---|
| configuration | 3 | next (repair approval pending), translator/alive (revision moved; reassessment not scheduled) |
| missing_instrument | 21 | survey artefacts exist, but no qualified deep-assessment instrument/packet has been run |
| activation_restriction | 1 | stephanie requires session re-execution; protected/hosted lanes remain blocked |
| missing_evidence | 18 | no evaluation artefact/claim document (16) or a deep assessment blocked on retained evidence (writer, bookbuilder) |
| missing_profile | 0 | all 43 have a profile record |
| unavailable_repo | 0 | all 43 directories exist |
| unsupported_structure | 0 | all 43 are git repositories |
| implementation_defect | 0 | the old 6-repo observation defect is fixed; before the fix it affected 37 repositories |

Observation blockers before the fix: **37 implementation_defect, 6 none**. After: **0 implementation_defect, 43 none**.

## 3. Capability consumer map

Built by `C:\Projects\inspect\scripts\build_consumer_map.py` from:

- `output/ecosystem/capabilities.json` (545 capabilities);
- `output/consumers/mission/usage.json` (291 matching usage records);
- `output/ecosystem/opportunities.json` (actual Inspect opportunities);
- `output/ecosystem/dependencies.json`;
- explicit source/config/API evidence in the consuming repositories.

Outputs (additive companion files, not a competing registry):

- `C:\Projects\inspect\output\consumers\mission\consumer-map.json` — `inspect-consumer-map-v1`;
- `C:\Projects\inspect\output\consumers\mission\integration-opportunities.json` — `inspect-integration-opportunities-v1`;
- contract note: `C:\Projects\inspect\docs\consumer-map-contract.md`.

### Counts

| Measurement | Actual |
|---|---:|
| Capabilities mapped | 545 |
| Capabilities with an Inspect usage record | 291 |
| Capabilities with an observed cross-repository consumer | 11 |
| Observed consumer edges | 12 |
| Capabilities with no observed cross-repository consumer | 534 |
| Capabilities with an evidence-backed potential consumer | 6 |
| Integration opportunities generated | 6 |

Observed consumers are source/config/API-call edges, not documentation mentions:

| Capability (owner) | Observed consumer | Evidence kind |
|---|---|---|
| next `research-store-persistence` | mission `next-adapter` | read-only SQL/config |
| next `record-decision-history` | mission `next-adapter` | read-only SQL/config |
| work `inspect-opportunity-dossier` | mission `work-adapter` | CLI/API call |
| writer `readability-audit` | mission `writer-adapter-action` | CLI/API call |
| worker `service-health-and-transport` | mission `worker-runtime-adapter` | GET /health |
| worker `model-catalogue-discovery` | mission `worker-runtime-adapter` | GET /v1/models/availability |
| worker `usage-report` | mission `worker-runtime-adapter` | GET /v1/models/usage |
| worker `submit-work-request` | mission `worker-harness` | POST /v1/work contract |
| worker `submit-work-request` | work `request-worker-analysis` | POST /v1/work |
| worker `retrieve-work-result` | work `request-worker-analysis` | GET /v1/work/{id} |
| inspect `aggregate-ecosystem-inventory` | mission `inspect-integration` | consumer snapshot files |
| praxis `export-advisory-proposal` | mission `praxis-proposals` | imported proposal contract |

The remaining **534** capabilities have no observed cross-repository consumer. That is a recorded absence, not proof that no consumer exists. `current_consumer` remains null for records the Inspect source does not map.

## 4. Integration opportunities

Six evidence-backed, unimplemented opportunities are exposed in the Opportunities tab:

| ID | Capability | Potential consumer | Gap |
|---|---|---|---|
| OPP-NEXT-WORK-EXPORT | next `read-only-research-export` | work | Next emits `next-research-export-v1`; Work validates `next-discovery-export-v1`; no producer for Work's schema was found. |
| OPP-PRAXIS-EFFECTIVENESS-MISSION | praxis `compare-effectiveness-advisory` | mission | The effectiveness decision has no downstream consumer (`opp-effectiveness-no-consumer-6f1b3d`). |
| OPP-WRITER-GATE-MISSION | writer `gate-quality-gate` | mission | The gate is hidden under MRI and has no first-class contract (`opp-gate-top-level-missing-4b9f13`). |
| OPP-WORKER-USAGE-FINDINGS-MISSION | worker `usage-findings` | mission | Usage/evidence observability lacks a CLI/JSON surface (`opp-missing-integration-usage-cli-77a40f`). |
| OPP-WORKER-CLIENT-WORK | worker `worker-client-library` | work | WorkerClient covers two endpoints and the CLI bypasses it; Work maintains a separate client (`opp-underutilized-client-library-5f8ad1`). |
| OPP-NEXT-FRONTIER-REIN | next `run-research-frontier-discovery` | mission | Frontier discoveries do not enter the opportunity/decision lifecycle; REIN sees only outcome rows (`opp-research-frontier-no-bridge-f1b659`). |

Each record carries evidence paths, expected benefit, required implementation, dependencies, limitations, acceptance criteria, and `implementation_status=not-implemented`. None was implemented.

## 5. Individual research discoveries

The actual source is `C:\Projects\next\research\outcomes\research-outcomes.jsonl` (15 lines). Nine lines carry individual discovery ids: seven `discovery-arxiv:*` and two `DISC-C09-*`. Those exact rows are exposed; no discovery is manufactured from the snapshot's 9-discovery aggregate.

| Measurement | Actual |
|---|---:|
| Outcome rows | 15 |
| Individual discovery rows | 9 |
| Independent verification blocked | 15/15 |
| Dispositions | 3 benefit-in-pilot, 1 no-benefit, 5 no-change, 4 pending-assessment, 2 regression |
| Discovery states | 2 newly_discovered, 2 investigation_required, 5 previously_assessed, 0 rejected_or_deferred, 0 incorporated |

Each discovery exposes id, source (`arxiv:*` / `next-frontier:*`), title, hypothesis, project applicability (book/chapter and Stephanie target where recorded), evidence level, assessment status, experiment/proposal refs, recommended disposition, and limitations. Receipts: `final-research.json`, `09-research-discoveries.png`, `21-research-final.png`, `23-discovery-detail-final.png`.

## 6. Action generation and pending retention

The existing `rein-action-proposal-v1` store was reused. No second store was created.

Queue after expansion: **184 current findings**:

| Bucket | Count |
|---|---:|
| Corrective | 48 |
| Verification | 15 |
| Unresolved investigation | 8 |
| Blocker resolution | 5 |
| Coverage gap | 38 |
| Integration opportunity | 48 (42 Inspect opportunities + 6 capability integration) |
| Research opportunity | 20 |
| Approval requirement | 2 |

Additional queue signals: **1 confirmed defect**, **54 stale**, **11 negative results retained**, **10 unresolved research outcomes**, **1 blocked workflow**, **38 coverage gaps**, **6 capability integration items**. Excluded from the default queue: 28 historical attention, 38 completed/inventoried portfolio records, 5 NO_CHANGE research outcomes.

Coverage actions use `source_kind=portfolio` with the repository id; capability integration actions use `source_kind=capability` with the composite id `owner:capability`. Composite ids are required because two capability ids exist in more than one repository (`cli-command-dispatch`, `web-dashboard`).

### Live action

| Field | Value |
|---|---|
| New action | `rein-action-237d60a5dedd9957` |
| Source | `capability` / `next:read-only-research-export` |
| Category | `INTEGRATE` |
| Status | `pending` |
| Stale | `true` — recorded revision `d8208b0…` vs observed `4d971f5`; later observation 2026-12-04 |
| Approved | `false` |
| Dispatchable | `false` |
| Duplicate attempt | returned `Already saved as pending: rein-action-237d60a5dedd9957` |
| Existing action | `rein-action-4958b1cea2ee5aab` remains `pending`, stale, not approved, with its original 3-event history |
| Restart persistence | both pending actions present after two Mission restarts |
| Approval-style status | rejected with HTTP 422 in the focused test |

Receipts: `06-action-saved.png`, `08-action-duplicate.png`, `17-pending-action-detail.png`, `final-actions.json`, `preserved-action-history.json`, `pre-second-restart-actions.json`, `post-second-restart-actions.json`.

The new action derives from stale consumer-map evidence, so it remains stale and non-dispatchable even after new observation. Collecting evidence did not make it executable.

## 7. Live acceptance

Actual Chromium sessions against `http://127.0.0.1:8790/rein`:

1. Opened Overview. It showed the 43 inventoried/profiled records, **43/43 observed**, **6/43 deep assessed**, **0/43 assessed at current revision**, **0/43 independently verified**, and the blocker split.
2. First authorised refresh (API) completed **43/43 in 4 batches**, 0 failed, 26 revision changes. The historical assessment stayed `2026-11-30 / 81f185647eb167d2`.
3. Clicked **Refresh evidence** in the live UI. The UI showed `2026-12-04 · 43/43 campaign repos observed; 43 in the assessment snapshot; assessment not re-run. · 26 revision changes.` (`02-refresh-result.png`).
4. Opened **Portfolio**, inspected the coverage matrix and filtered to **missing_instrument** (21 of 43). Screenshots `11-portfolio-coverage.png`, `12-portfolio-missing-instrument.png`.
5. Opened **Opportunities**, inspected the evidence-backed integration list, opened **Bridge Next's research export to Work's import contract**, and reviewed its capability, potential consumer, observed-consumer count, gap, evidence, dependencies, limitations, and acceptance criteria (`05-integration-prompt.png`, `07-integration-detail.png`).
6. Generated the corresponding engineering proposal, saved it through the existing pending contract, and saw `Saved as pending rein-action-237d60a5dedd9957. Not approved; no execution.` (`06-action-saved.png`).
7. Repeated the generation/save. The UI returned `Already saved as pending: rein-action-237d60a5dedd9957` (`08-action-duplicate.png`).
8. Reloaded the page and reopened Actions; the pending record and stale warning remained (`15-actions-after-reload.png`).
9. Opened the pending action detail. It showed `STALE EVIDENCE`, `NOT APPROVED`, the revision change, and `Pending retention is not approval and has no execution route.` (`17-pending-action-detail.png`).
10. Opened **Dispatch preview**. It returned **BLOCKED** with 0 qualified dispatch routes (`16-dispatch-blocked.png`; `final-dispatch.json`).
11. Restarted Mission twice (after AR-06 completed). Both pending actions persisted; the full 16-key/status Praxis proposal set was identical before/after both restarts (`post-restart-praxis-proposals.json`, `post-second-restart-praxis.json`, `post-final-restart-praxis.json`). AR-06 files were not touched.
12. Final browser request log: 106 requests, 104 GET, 2 POST (refresh and pending-action save). **0** POSTs to `/v1/work`, `/api/work-envelopes`, dispatch, or execution endpoints (`live-browser-requests-final.json`, `live-browser-requests-actions.json`).

Screenshots: `01-overview.png`, `02-refresh-result.png`, `03/04-opportunities.png`, `05-integration-prompt.png`, `06-action-saved.png`, `07-integration-detail.png`, `08-action-duplicate.png`, `09-research-discoveries.png`, `10-discovery-detail.png`, `11-portfolio-coverage.png`, `12-portfolio-missing-instrument.png`, `13/22-actions-*.png`, `15-actions-after-reload.png`, `16-dispatch-blocked.png`, `17-pending-action-detail.png`, `18-overview-after-restart.png`, `19-actions-after-restart.png`, `20-overview-final.png`, `21-research-final.png`, `23-discovery-detail-final.png`.

## 8. Tests and build

| Check | Command | Actual result |
|---|---|---|
| Focused backend | `.venv\Scripts\python.exe -m pytest backend/tests/test_rein_operational.py backend/tests/test_rein_ui03.py backend/tests/test_migrations_and_seed.py -q` | **19 passed**, 1 warning, 12.68 s |
| Focused frontend | `npx vitest run src/test/ReinPage.test.tsx src/test/ReinOperational.test.tsx` | **2 files passed; 23/23 tests passed** |
| Production build | `npm run build` | **success**, 0.94 s, only the pre-existing chunk-size warning |
| Full frontend | `npm test -- --reporter=dot` | **4 failed files / 37 passed files (41); 8 failed / 255 passed (263)** |
| Unrelated full-run diagnosis | `npx vitest run src/test/InspectPage.test.tsx src/test/LivingBookPage.test.tsx` | **2 files passed; 10/10 passed** — the full-run failures are flaky/environmental |
| Pre-existing Publishing/Stephanie | `npx vitest run src/test/Publishing.test.tsx src/test/StephaniePanel.test.tsx` | **2 files failed; 6 failed / 9 passed** — same baseline family; Stephanie expects port 8766 while current code posts to 8767 |
| Ruff | `.venv\Scripts\python.exe -m ruff check backend/mission_control/api/rein.py backend/mission_control/rein backend/tests/test_rein_ui03.py backend/tests/test_rein_operational.py` | **All checks passed** |

The 8 full-suite failures are not REIN files: `InspectPage` and `LivingBookPage` pass 10/10 in isolation; `Publishing` (3) and `StephaniePanel` (3) reproduce in isolation and predate this commission. They are recorded, not rewritten.

Focused tests added in `backend/tests/test_rein_ui03.py` cover: repository classification for every blocker class; observation/survey never upgrading to assessment; exact research discovery rows; observed vs potential consumers; coverage and integration queue generation; capability source binding; stale detection; duplicate handling; approval restriction; coverage and research API exposure.

## 9. Files changed / created

Mission:

- `backend/mission_control/api/rein.py` — coverage, consumer-map, integration-opportunity endpoints; composite capability source ids; annotated catalogue.
- `backend/mission_control/rein/coverage.py` — new coverage projection and blocker matrix.
- `backend/mission_control/rein/consumers.py` — new read-only consumer-map loader/annotator.
- `backend/mission_control/rein/catalogue.py` — composite `source_finding_id` for capability records.
- `backend/mission_control/rein/queue.py` — coverage-gap, capability-integration, blocked-workflow, stale/defect generation and counts.
- `backend/mission_control/rein/refresh.py` — all-snapshot campaign and batched invocation.
- `backend/mission_control/rein/research.py` — 9 individual discovery rows, states, applicability, recommended dispositions.
- `backend/tests/test_rein_ui03.py` — new focused tests.
- `frontend/src/features/rein/rein-model.ts` — coverage/consumer/discovery/queue types and integration seed.
- `frontend/src/pages/ReinPage.tsx` — coverage indicators, blocker filter, integration opportunity list/detail, consumer mapping, discovery list/detail, queue filters/badges.
- `frontend/src/test/ReinOperational.test.tsx` — updated fixtures and 3 new UI tests.
- `docs/acceptance/REIN-UI-03/*` — report, acceptance JSON, matrix, screenshots, logs, receipts.

REIN:

- `scripts/readonly_refresh.py` — full-snapshot sequential batching (max 12 per scheduler job), explicit skipped/unsupported records.

Inspect:

- `scripts/build_consumer_map.py` — new deterministic generator.
- `output/consumers/mission/consumer-map.json` — 545 capability records.
- `output/consumers/mission/integration-opportunities.json` — 6 opportunities.
- `docs/consumer-map-contract.md` — concise additive contract note.

Next: no files changed. Sources inspected read-only.

## 10. Remaining blockers

1. **Deep assessment remains 6/43.** Twenty-one repositories have survey artefacts but no qualified deep instrument; eighteen lack an evidence base or are blocked on retained evidence. Observation is not assessment.
2. **All six deep assessments have moved from their snapshot revisions.** `assessed_at_current_revision` is 0/43. Reassessment is not scheduled.
3. **Independent verification is 0/43.** No independent verifier reproduced the portfolio records. The research outcomes are also 15/15 verification-blocked.
4. **The consumer map is bounded and static.** It proves 12 explicit edges; 534 capabilities have no observed consumer. Absence is not proof of no consumer.
5. **Only 9 discovery rows are exposed.** Nine actual discovery rows exist in the JSONL. Additional Next frontier discoveries are not exposed by the current export; no rows were invented.
6. **No dispatch/approval contract exists.** The pending store cannot approve, dispatch, or execute. The preview remains BLOCKED.
7. **Full-suite unrelated failures remain** in Publishing/Stephanie; Inspect/LivingBook are flaky under the concurrent full run and pass in isolation.

## 11. Reproduction commands

```powershell
# Baseline / final live state
Invoke-RestMethod http://127.0.0.1:8790/api/health
Invoke-RestMethod http://127.0.0.1:8790/api/rein/status
Invoke-RestMethod http://127.0.0.1:8790/api/rein/coverage
Invoke-RestMethod http://127.0.0.1:8790/api/rein/opportunities?limit=600
Invoke-RestMethod http://127.0.0.1:8790/api/rein/research
Invoke-RestMethod http://127.0.0.1:8790/api/rein/queue?limit=500
Invoke-RestMethod http://127.0.0.1:8790/api/rein/actions
Invoke-RestMethod http://127.0.0.1:8790/api/rein/dispatch

# Authorised read-only refresh
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8790/api/rein/refresh -ContentType 'application/json' -Body '{}'

# Rebuild Inspect consumer map
cd C:\Projects\inspect
python scripts\build_consumer_map.py

# Focused tests / build
cd C:\Projects\mission
.venv\Scripts\python.exe -m pytest backend/tests/test_rein_operational.py backend/tests/test_rein_ui03.py backend/tests/test_migrations_and_seed.py -q
cd frontend
npx vitest run src/test/ReinPage.test.tsx src/test/ReinOperational.test.tsx
npm run build
```

## Acceptance artifacts

- `ACCEPTANCE.json` — machine-readable summary.
- `coverage-matrix.csv` — 43-row repository matrix.
- `final-*.json` — final API receipts, including `final-consumer-map.json` and `final-integration-opportunities.json`.
- `runner-all-test.json` — direct `--repos all` runner receipt: 43/43, 4 batches.
- `live-*.json` — live refresh, coverage, opportunities, research, queue, actions, browser requests.
- `focused-backend-tests.log`, `focused-frontend-tests.log`, `final-build.log`, `full-frontend-tests.log`, `isolated-inspect-livingbook.log`, `pre-existing-publishing-stephanie.log`.
- Screenshots enumerated in section 7.
