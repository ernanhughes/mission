# Source registry

**Snapshot date:** 2026-12-04. Repository refs below are local HEADs observed for HARNESS-00. A clean/dirty label describes the inherited working tree, not this investigation. Tests and live systems were not exercised.

## Repositories

| Repository | HEAD | Start-of-work state | Evidence read |
|---|---:|---|---|
| C:\Projects\mission | 7b49310 | main, about 152 existing dirty entries | AGENTS.md; README.md; PROJECT-INTELLIGENCE.md; MC10-WORKFLOW-CONTRACT.md; MC11-TEMPLATES-AND-LANGUAGE.md; docs/programmes/HARNESS-EVOLUTION-01 reports, contracts and inventories; workflow/API source |
| C:\Projects\stephanie | bf5d2cf2 | codex/ar06-loop-live-qualification, 5 modified files | README.md; sis/main.py; Worker service paths |
| C:\Projects\worker | b588d80 | main, clean | README.md; src/server, schema, executors, model runtime/usage packages |
| C:\Projects\work | 99f555f | main, clean | README.md; docs/NEXT_CONTRACT.md |
| C:\Projects\workbench | 9fe6386 | main, 1 modified file | AGENTS.md; docs/contract.md; briefing.md; workflow/knowledge source |
| C:\Projects\writer | bd6b6f0f1 | main, clean | README.md; docs/architecture/overview.md; Mission integration descriptions |
| C:\Projects\next | 4d971f5 | main, clean | next/export.py; tests/test_export_contract.py |
| C:\Projects\rein | 0d37eab | main, 1 untracked directory | README/docs and mission integration references; limited source inspection |
| C:\Projects\check | 1eadfdf | main, 8 dirty entries | README.md; src/check and integration references |
| C:\Projects\inspect | b880993 | main, clean | README and read-only capability report paths |
| C:\Projects\zeromodel | 282e921 | main, clean | README and artifact/verification paths |
| C:\Projects\alive | 3e78eb52 | main, clean | README.md; docs/ARCHITECTURE.md; docs/ALIVE-02-DESIGN.md |
| C:\Projects\cocoder | ee56056 | main, clean | Mission integration and MC10/MC11 contracts; README not deeply inspected |
| C:\Projects\praxis | cc79961 | main, clean | docs/research/PRAXIS-WORKER-INTEGRATION.md; Mission prior H0/H1/H5 results |
| C:\Projects\improve | 745d0ca | main, clean | repository/research paths discovered; limited source inspection |
| C:\books\harness | b27b6a5 | main, clean | README.md; AGENTS.md; content/planning structure |
| C:\books\pi | 2f67603 | main, clean | README.md; AGENTS.md |
| C:\book-projects\pi-agents | 5bc4e63 | main, clean | README.md and examples layout |

At investigation start, the captured Mission status summary reported 152 dirty entries. At completion, git status --porcelain --untracked-files=all reported 176 entries, including these 21 new package files. The earlier summary did not record its untracked-file expansion mode, so the counts are not strictly comparable; file-level status confirms this task added only the planning directory. Other inspected repository HEADs and dirty counts match the initial snapshot. Existing dirty files were not edited intentionally.

## HARNESS-02A-R1 context-reconciliation snapshot — 2026-12-04

This snapshot supersedes older revisions for current handoff purposes; the HARNESS-00/HARNESS-01 tables above remain historical records. Full current details and dirty-state preservation instructions are in `CURRENT-HANDOFF.md`.

| Repository / system | Revision / state | Evidence consulted |
|---|---|---|
| C:\Projects\mission | `main` `9070595`, 179 dirty entries before this documentation update | Git HEAD/status; API Harness source; docs 23–24; `D:\tools\mc.bat status` |
| C:\Projects\writer | `main` `47f6f647d`, 1 dirty entry: `config/web/projects.yaml` Harness registration | Git HEAD/status/diff; read-only Writer editing status for report `edit-20261204T005824203220Z-2fddb251c810` |
| C:\Projects\worker | `main` `b588d80`, clean | Git HEAD/status; Worker status and read-only route catalogue/availability from prior 02A preflight |
| C:\Projects\workbench | `main` `9fe6386`, 1 dirty entry: `workbench.cmd` | Git HEAD/status; read-only `GET /api/chapter-improve/config` (feature disabled because author pairing is disabled) |
| C:\Projects\check | `main` `306a42b`, clean | Git HEAD/status; commit identity verified |
| C:\books\harness | `main` `25f0a4e`, 20 untracked entries under `chats/` and `edition-2/` | Git HEAD/status; no files modified by context-reconciliation task |
| Production applications | Mission `8790` and five core services healthy | `D:\tools\mc.bat status` |
| Verification instance | Port `8791` has no listener | `Get-NetTCPConnection -LocalPort 8791 -State Listen` returned no rows |

Mission `9070595` is “CHECK-05: copy full repair detail and record copy verification” and is a descendant of `56a94e6`, “CHECK-05: complete Check operational integration in Mission Control.” Check `306a42b` is “CHECK-05: bounded config interface and operational integration support.” The exact Writer modification is the 26-line Harness project registry entry already described in doc 24; it was not an unexplained concurrent edit.

The book's Writer report remains `stale: false` for the registered original chapter directory. The report was generated at `b27b6a5`; commits after that revision include chat archives, and the 20 current untracked files are in the separate `edition-2/` tree. They are outside the Writer registry's `content/books/harness/*.md` source. Do not mix Edition 2 into the frozen baseline without an explicit decision.

## Local authoritative documents

- Mission Control project guidance: C:\Projects\mission\AGENTS.md.
- Prior harness research: C:\Projects\mission\docs\programmes\HARNESS-EVOLUTION-01\H0-H1-FINAL-REPORT.md; H0-ECOSYSTEM-CAPABILITY-INVENTORY.md; H0-CAPABILITY-OWNERSHIP-MATRIX.md; H1-EXTERNAL-IMPLEMENTATION-REVIEW.md; H2 architecture/contract records; H3/H4 evaluation reports; H6-FINAL-REPORT.md; H7-INTEGRATION-INPUTS.md.
- Worker integration: C:\Projects\mission\docs\MC10-WORKFLOW-CONTRACT.md; C:\Projects\praxis\docs\research\PRAXIS-WORKER-INTEGRATION.md.
- ALIVE event/lifecycle: C:\Projects\alive\docs\ARCHITECTURE.md; docs/ALIVE-02-DESIGN.md.
- Pi writing session and policy: C:\Projects\workbench\docs\contract.md; AGENTS.md.
- Harness book constraints: C:\books\harness\AGENTS.md and README.md.
- Pi Agents version pin: C:\books\pi\AGENTS.md and C:\book-projects\pi-agents\README.md.

## Primary external references

Checked 2026-12-04 through official repositories / arXiv abstract. Branch tip is not pinned to a downloaded commit; cite as a dated public-page observation.

1. Pi toolkit (MIT): https://github.com/earendil-works/pi
2. DeepSeek Harness (MIT): https://github.com/deepseek-ai/deepseek-harness
3. pi-harness by wangmiaozero (AGPL-3.0): https://github.com/wangmiaozero/pi-harness
4. *A Programming Paradigm for Spatiotemporal Composability*, arXiv:2608.25512 v1: https://arxiv.org/abs/2608.25512
5. Separate project pi-harness/pi-harness, not the Pi framework or wangmiaozero app: https://github.com/pi-harness/pi-harness

## Evidence limit

Public-page descriptions and license labels were checked; external source code was not cloned, built or audited line by line. Internal prior H1 analysis covers more projects and must be consulted before licensing or runtime decisions.

## HARNESS-02A-R1 resume source snapshot — 2026-12-04

This snapshot supersedes the earlier repository refs above for the current R1 handoff. Counts are read-only observations, not authorship claims.

| Repository | Branch / revision | Working tree | Evidence inspected |
|---|---|---:|---|
| `C:\Projects\mission` | `main` / `9c06a62` | 14 entries after this R1 update | Source preflight, typed Worker request, Writer request adapter, focused tests and updated R1 programme records |
| `C:\Projects\writer` | `main` / `4347ff10c` | clean | Writer registered chapter configuration; exact-source validation service, immutable receipt store and editorial-candidate POST/GET routes |
| `C:\Projects\workbench` | `main` / `d56221b` | clean | Chapter Improve API's pairing and PostgreSQL gates; prior read-only runtime config reports pairing disabled |
| `C:\Projects\worker` | `main` / `b588d80` | clean | Public `worker.work-request.v1` contract and existing route-governance instructions; no request made |
| `C:\books\harness` | `main` / `25f0a4e` | 53 untracked entries | Status only; untracked material preserved and excluded from the registered 30-chapter target |

No Writer or Workbench file, service, database, model route, manuscript or Git history was changed in this slice. No Worker request or inference occurred. Mission also added a tested but not yet wired resolver for active Work Envelopes with exact scope digests. The Mission suite `backend/tests/test_harness_book_purpose.py` passed 12 tests (0.23s); `compileall` and `git diff --check` completed without code/whitespace errors (Git emitted only line-ending normalization warnings).


## HARNESS-02A-R1 context-recovery snapshot — 2026-12-04

| Source | Latest observed state | Evidence / limits |
|---|---|---|
| Mission | `main` `9070595`; 241 entries from `git status --short --untracked-files=all` | 38 current status entries are in this Harness documentation package. The remainder includes existing Harness, REIN/AR and other work. Counts do not establish authorship; preserve all. |
| Writer | `main` `47f6f647d`; 1 dirty entry (`config/web/projects.yaml`) | Exact diff is the HARNESS project registration; read-only Writer status says baseline `stale: false` for its registered corpus. |
| Worker | `main` `b588d80`; clean | Read-only status/catalogue checks from prior 02A preflight. |
| Workbench | `main` `9fe6386`; 1 dirty entry (`workbench.cmd`) | Preserved; no edit by this stage. |
| Check | `main` `306a42b`; clean | Read-only Git status and revision check. |
| Harness book | `main` `25f0a4e`; 20 untracked files under `chats/` and `edition-2/` | Preserved; Writer's registered source covers original numbered chapter corpus only. |
| Runtime | Mission port 8790 and five core services healthy; port 8791 not listening | `D:\\tools\\mc.bat status` and listener check; no restart or deployment. |

The full R1 commission, book-purpose contract and CH02 finding bodies were not found in the accessible sources. See documents 25–30 and `CURRENT-HANDOFF.md`; implementation remains paused. No inference, manuscript passage disclosure, service restart, staging, commit or push occurred during this context-recovery documentation work.




## HARNESS-02A-R1 recovery and authorization event — 2026-12-04

Recovered documents 25–27 were verified against `SHA256SUMS.txt`. The archive itself was not found in Downloads during the check; extracted source documents were already present in this package. The recovery README identifies the original conversation provenance and the distinction between architectural review, proposed implementation commission and proposed book purpose.

The programme owner explicitly approved the recovered R1 implementation commission and separately confirmed the proposed book-purpose contract on 2026-12-04. See `31-HARNESS-02A-R1-SOURCE-RECOVERY.md` and `OWNER-DIRECTION.md`. This authorizes implementation within R1 only. It does not authorize inference, manuscript-passage disclosure, production restart, canonical manuscript changes, HARNESS-02B, commit or push.

## HARNESS-02A-R1 engineering and ecosystem-evidence snapshot — 2026-12-04

| Source | Evidence incorporated | Limits |
|---|---|---|
| Mission source | `backend/mission_control/harness_book_purpose.py`, `api/harness.py`, Harness UI and focused tests | Working-tree changes are not independently reviewed; no Worker inference or production deployment |
| Writer | Retained report `edit-20261204T005824203220Z-2fddb251c810`; source digests checked for 30 registered chapters | Mechanical findings are review prompts, not editorial defects; edition-2 remains excluded |
| Worker | Read-only catalogue, preflight and cached availability observations in document 33 | Current quota/admission unknown; no discovery or inference run; no reservation created |
| Workbench | Read-only `/api/chapter-improve/config` result recorded in document 33 | Pairing disabled; no restart, enablement or acceptance-boundary bypass |
| REIN-UI-03 | `docs/acceptance/REIN-UI-03/REPORT.md`, receipts and screenshots | Reported operational evidence; no new live verification; no pending-action dispatch |
| AR-06 | `docs/programmes/ARTIFACT-REVIEW/AR-06-ACCEPTANCE.md`, `docs/acceptance/AR-06-FINAL/REPORT.md` | Conversational gate NOT MET; workflow-control cause remains unconfirmed |

Changes in this snapshot include documents 32–34 and R1 implementation work described in `CURRENT-HANDOFF.md`. The short purpose suite passed 5/5 (0.18s), the frontend outcome suite passed 2/2 (0.78s), and Python compileall succeeded. The long browser HarnessPage test was intentionally deferred. No full suite, Worker inference, service restart or manuscript write occurred in this pass. All other dirty files/workstreams remain preserved.

## HARNESS-02A-R1 lifecycle implementation follow-up — 2026-12-04

Independent review follow-up confirmed that Mission's Worker usage/cost evidence digest is bound into settlement and mismatches are rejected, but raw evidence recovery, production authorization/reservation issuance, and ambiguous dispatch recovery remain open. The lifecycle now requests learning context by the verified project/objective identity; a miss returns no outcome context, but no workflow outcome persistence was added. Mission focused suites pass 34/34 in 2.61s. Worker config contains separate private single-route generator (`default_deepseek_go`) and evaluator (`default_luna_go`) policies. The typed generator request explicitly supplies the generator policy in `execution.policy`. Mission now prepares a distinct-family evaluator contract using the successful generator result's observed model identity and verifies its candidate output binding; synthetic responses only are tested, and the evaluator is not dispatched or persisted. See document 38 for dispositions. No inference, production write/restart, manuscript edit, commit or push occurred.

## HARNESS-02A-R1 operational integration closure direction — 2026-12-04

Document 41 preserves the supplied owner direction verbatim (SHA-256 `ACD3467906EAD38C4447229E741433B972821CC5EC009C32BB2793FEFDDE3A28`). It sets the next work priority to an actual isolated Mission→Writer→Workbench fixture and orders five scoped deliverables. The instruction explicitly forbids live inference, production approval/reservation, production writes/restarts, manuscript changes, and commit/push. No external operation was performed to record it.

## HARNESS-02A-R1 cross-application qualification — 2026-12-04

| Repository | Revision / worktree observation | Relevant qualification |
|---|---|---|
| `C:\Projects\mission` | `main` / `5a01cb3`; existing dirty tree preserved | Mission source-span and Workbench request adapters; three new long integration cases |
| `C:\Projects\writer` | Previously reported `main` / `47f6f647d`; no Writer files changed by this fixture | Actual Writer HTTP route, candidate validation service and temporary SQLite receipt store; validation response synthetic |
| `C:\Projects\workbench` | `main` / `d56221b`; existing dirty source/test files preserved | Actual Workbench app and durable admission exercised; exact-text CRLF identity correction added |
| Harness corpus | No worktree access or source changes | Temporary synthetic book repository only; registered 30-chapter corpus untouched |

The combined focused run passed 29/29 in 15.46s: Mission cross-application fixture, Mission lifecycle tests and Workbench candidate-admission tests. The new fixture uses temporary repositories/stores and synthetic Worker output; no model, production endpoint, database, or service was used. Full details and limitations are in document 42. No staging, commit, push, cleanup or restart occurred.

## HARNESS-02A-R1 Worker result recovery disposition — 2026-12-04

Worker inspection at `b588d80` confirmed complete results are held in `WorkerService` memory and `/v1/work/{id}` reads that memory; its optional execution summary ledger retains metadata/digests, not private response bodies. The existing Worker working-tree change to `worker.models.yaml` was preserved. No Worker source was changed.

Mission now persists unresolved dispatch/response state into the existing Work Outcome execution link, leaves the reservation claimed, and refuses duplicate dispatch. The focused combined synthetic run passed 37/37 in 22.19s. See document 43 for retention limits and source-path evidence. Successful Worker result recovery remains unimplemented; do not describe Priority 2 as closed.

## HARNESS-02A-R1 integration-closure continuation — 2026-12-04

The programme owner supplied the review and focused continuation in document 44, preserved verbatim (SHA-256 `7A952AF9CC1B40D20BCE1521F810DF306B2899902DBCE79CFA5E8CE142FCCF58`). It accepts the bounded scope of documents 42–43 and authorizes continued synthetic R1 engineering in the existing five-priority sequence. It adds F11–F14: preparation before claim, three alternatives/evaluation invocations and cost plan, verified Workbench assessment provenance, and new workflow outcome persistence. It explicitly withholds HARNESS-02B, all live inference, production application operations, canonical manuscript modification and commit/push. Work has not yet been performed under this continuation at this record's creation.

## HARNESS-02A-R1 integration continuation implementation — 2026-12-04

Implementation and evidence are recorded in [45](45-HARNESS-02A-R1-INTEGRATION-CONTINUATION-IMPLEMENTATION.md). Source paths changed for this continuation:

| Repository | Paths | Evidence / boundary |
|---|---|---|
| Mission | `backend/mission_control/harness_cultivation.py`; `backend/mission_control/work_observation/envelopes.py`; `backend/tests/test_harness_cultivation_lifecycle.py`; `backend/tests/test_work_envelope.py`; `docs/architecture/cultivation-harness/21-BOOK-LEARNING-RECORD.md` | Prepare/revalidate before claim; exact stable Worker request identity; opt-in recovery continuation; unresolved Work Outcome recovery and settlement; objective-scoped synthetic learning record |
| Worker | `src/core/harness-result-retention.ts`; `src/core/worker.ts`; `src/factory.ts`; `src/schema/request.ts`; `src/server/server.ts`; `tests/harness-result-retention.test.ts` | Opt-in private result cache, bounded storage, expiry/deletion, keyed loopback route; synthetic process-state-loss checks and TypeScript typecheck. `worker.models.yaml` is pre-existing and preserved. No service restart/configuration occurred. |
| Workbench | `src/workbench/review_studio_candidates.py`; `tests/test_review_studio_candidate_admission.py` | Candidate-bound assessment provenance with distinct evaluator family; synthetic completed assessment retained as pending proposal provenance. |
| Mission docs | `16-STATUS.md`, `COMMISSION-REGISTER.md`, `CURRENT-HANDOFF.md`, `README.md`, `SOURCE-REGISTRY.md`, `40-HARNESS-ENGINEERING-FEEDBACK-PACKET.md`, and document 45 | Progress/research record only; R1 stays open and operational restrictions remain. |

Focused results: the current Mission lifecycle and Work Outcome suites passed 26 tests; the Mission loopback-only Worker result GET adapter passed 2; Worker retention/request-ID tests passed 18 and `tsc --noEmit` passed; the combined Mission adapter → actual temporary Writer/Workbench APIs/stores fixture passed 4 using a synthetic HTTP transport and Worker result; Workbench provenance/admission passed 3. All results and assessments are synthetic. Worker retention storage and keyed GET routing are separately tested against an in-process Worker HTTP server, but the combined fixture does not connect to that server. Evaluator dispatch/authorization, production authorization/reservation provisioning and independent final review remain open. Four actual model calls ($0.003060 dated allowance-equivalent estimate, proposed $2 reservation) are a planning allocation only; no route/quota check or authorization was made. No inference, production service operation, manuscript write, commit or push.

## HARNESS-02A-R1 final engineering closure commission — 2026-12-04

Owner's assessment and complete closure instructions are preserved verbatim in [document 46](46-HARNESS-02A-R1-FINAL-ENGINEERING-CLOSURE-COMMISSION.md), SHA-256 `E50A09527288D489EACEDA1AB9BD96467E3E298A0B7F2D6127612CD678B93F9A`. The owner accepts document 45's bounded Worker recovery and pre-claim preparation evidence; R1 remains open. Work now authorized is limited to final R1 engineering, synthetic qualification and a proposed operational decision package. No live model call, real approval/reservation, production write/restart, manuscript disclosure/edit, pairing bypass, commit/push or HARNESS-02B is authorized. Document 46 adds evaluator lifecycle and recovery, synthetic authorization/reservation provisioning, automatic evidence-linked outcome persistence, a combined actual-service isolated fixture, resource-plan reconciliation, minimal fail-closed operator interaction and final independent review. The source repositories and previous uncommitted changes remain preserved.

## HARNESS-02A-R1 resumed implementation snapshot — 2026-12-04

| Repository / system | Current observed state | Handling |
|---|---|---|
| Mission | `main` `9070595`, 272 dirty entries; 45 entries in the Harness documentation package | Preserved; count includes this task's R1 updates and unrelated/concurrent REIN/AR/other docs and source work |
| Writer | `main` `47f6f647d`, 1 dirty entry (`config/web/projects.yaml`) | Preserved |
| Worker | `main` `b588d80`, clean | No changes |
| Workbench | `main` `9fe6386`, 1 dirty entry (`workbench.cmd`) | Preserved |
| Stephanie | `codex/ar06-loop-live-qualification` `bf5d2cf2`, 5 dirty entries | Git status only; not opened or modified in this resumed pass |
| Harness book | `main` `25f0a4e`, 53 untracked entries under `edition-2/` and `edition-2.zip` | Preserved; not registered as the target corpus |

Added the read-only `POST /api/harness/cultivation/preflight` contract and fixed-source verification helper. The focused purpose/source suite passed 8/8 (1.37s), the frontend submission-outcome suite passed 2/2 (0.78s), and Python compileall passed. No Worker request, inference, production restart, manuscript write, commit or push occurred. The route is not loaded into production; no deployment was performed. R1 remains in progress; see documents 35 and `CURRENT-HANDOFF.md`.
## HARNESS-02A-R1 source and request slice — 2026-12-04

This snapshot extends the earlier repository-status table above. The final focused backend suite in this pass is 10/10 (0.24s); Python compileall passed. See the latest `CURRENT-HANDOFF.md` and document 35 for exact behavior. The Worker payload builder and response validator remain local deterministic code and did not call Worker or retain candidates. Read-only Worker preflight reports quota unknown; no discovery or inference was performed.

## HARNESS-02A-R1 supplementary review snapshot — 2026-12-04

This snapshot records the repositories inspected for the supplementary lifecycle review. It does not claim authorship for pre-existing dirty changes. Full disposition: `38-HARNESS-02A-R1-LIFECYCLE-REVIEW-DISPOSITION.md`.

| Repository | Branch / revision | Working tree at review | Relevant change / evidence |
|---|---|---|---|
| `C:\Projects\mission` | `main` / `5a01cb3` | Dirty: cultivation coordinator/tests, status/handoff/register/README, new documents 37–38; other files listed by `git status --short` remain untouched | Actual Worker response normalization, exact Writer receipt binding, strict request-bound authorization shape and numeric cost checks; Mission focused tests 25/25 |
| `C:\Projects\worker` | `main` / `b588d80` | Dirty: `worker.models.yaml` | New `harness.cultivation.generator` policy is private, one attempt, exact `default_deepseek_go` route; parsed and asserted locally |
| `C:\Projects\writer` | `main` / `4347ff10c` | Dirty: pre-existing `docs/development/testing.md`; no Writer files changed in this review | Receipt schema inspected read-only; no Writer tests rerun this pass |
| `C:\Projects\workbench` | `main` / `d56221b` | Dirty: `src/workbench/review_studio_candidates.py` and `tests/test_review_studio_candidate_admission.py` | Mission provenance now records independent evaluation as `not_run`; targeted admission test passed 1/1 |
| `C:\books\harness` | `main` / `25f0a4e` | Untracked edition-2 and chat material; not touched | Original registered 30-chapter corpus remains the target; no manuscript was changed |

Mission `HEAD` and `origin/main` both read `5a01cb3` at the time of this snapshot. No repository was staged, committed, pushed, reset, cleaned or rebased. No production service or database was changed.

### Follow-on durable claim and reservation work

After this snapshot's initial lifecycle review, the current tree added and focused-tested the Mission-side durable claim and pre-provisioned reservation consumption/settlement behavior described in document 38. Current modified paths now also include `backend/mission_control/work_observation/envelopes.py` and `backend/tests/test_work_envelope.py`; the initial worker/receipt test counts in this file are historical. The claim is stored in existing Work Outcome rows and the reservation uses existing `Setting`, not a new ledger or schema. No production service or database was changed.

## HARNESS-02A-R1 closure follow-up — 2026-12-04

The owner re-presented document 46; the supplied attachment SHA-256 exactly matches the already preserved commission. No new scope or authorization was inferred. Independent review closed the owner-facing server reservation route criterion and found route-evidence defects. Mission now receives the expected route/policy from its coordinator calls, requires the qualified pair, compares both to each reservation, includes them in the claim digest, and persists the route; the combined fixture verifies one DeepSeek and three Luna records. Focused Work Envelope/API + integrated lifecycle tests pass 3/3. The API test covers provision/duplicate/refusal and the claim test covers route/policy mismatch and changed-route retry refusal. Independent static review confirmed these guards and the concurrency test logic. The operator panel displays the educational objective/finding after read-only preflight and distinguishes proposed live Worker route-admission probes from synthetic model execution; the Harness UI focused file passed 13/13. The PostgreSQL concurrency test passed 1/1 against a disposable PostgreSQL 17 container bound to loopback with database name exactly `mc_test`; its fixture verified database identity, raced distinct submissions, claimed reservations concurrently and settled four operations at exactly `$5`. The `--rm` container was stopped and Docker Desktop returned to stopped state. The independent reviewer found no remaining R1 engineering gap. **HARNESS-02A-R1 engineering is closed at synthetic isolated scope; HARNESS-02B remains NOT APPROVED.**

| Repository | Revision | Working tree observation | Relevant handling |
|---|---|---|---|
| `C:\Projects\mission` | `main` / `5a01cb3` | Dirty: current R1 changes plus existing unrelated work; no staging | Added bounded reservation API and focused test; updated R1 UI, decision package, handoff and status. No commit/push. |
| `C:\Projects\worker` | `main` / `b588d80` | Dirty: bounded retention/server/request changes and existing model config | Existing R1 HTTP fixture retained; no further Worker edits in this follow-up. |
| `C:\Projects\writer` | `main` / `4347ff10c` | Dirty: `docs/development/testing.md` | Preserved; no Writer edits in this follow-up. |
| `C:\Projects\workbench` | `main` / `d56221b` | Dirty: candidate assessment source/test | Preserved; no Workbench edits in this follow-up. |

No live model call, route probe, production approval/reservation, production database write, Mission service restart/deployment, manuscript disclosure/edit, or commit/push occurred. The only infrastructure started was the disposable test-only PostgreSQL container; it was stopped and removed. Independent review and the successful concurrent-consumption qualification are recorded in document 47.

## HARNESS-02B decision-package revalidation — 2026-12-04

The owner accepted document 47's synthetic R1 closure and authorized preparation of an operational decision package only. Mission's document 39 was revalidated against local read-only evidence: the registered Writer project still maps `harness` to `C:\books\harness` with training disabled; Chapter 17 at current book HEAD `25f0a4e` matches the recorded source SHA and remains byte-identical to the Writer baseline revision; the retained Writer report and finding ID/hash match the package. Mission's read-only project profile confirms the book identity and purpose revision; its candidate source preflight confirms the matching finding/source binding and `dispatch_authorized: false`. The fixed Mission objective is “How to recover from failures”; the detailed editorial framing is a proposed sub-objective for owner confirmation. `mc status` reported Mission, Worker, Writer and Workbench healthy; a GET to Workbench Chapter Improve configuration reports owner pairing disabled. Worker GET catalogue/preflight reports exact private single-route generator/evaluator policies, but both preflights are `PROCEED_WITH_UNKNOWN_STATE`, quota/authentication/request admissibility are unknown, and the availability cache is empty. Rates remain the 2026-11-08 schedule. No Worker route-probe POST or model call, approval/reservation, deployment/restart, pairing change, database write, passage disclosure, manuscript edit, commit or push occurred; the only POST was Mission's read-only candidate preflight. Candidate 2 remains proposed and unselected. See document 39 for the bounded six-call plan, proposed $3 reservation envelope and operational activation/rollback checklist.

## HARNESS-02B owner review and pending decisions — 2026-12-04

The owner-supplied operational decision review was copied verbatim to [document 48](48-HARNESS-02B-OPERATIONAL-DECISION-REVIEW.md), SHA-256 `26C65FE188610199E2CEFB84E5D7027AE09E9B083AFB067E2236C66355104102`. It accepts the decision package and recommends Candidate 2, the bounded sub-objective, two route probes, passage disclosure conditional on qualification, a `$3` reservation plan, four editorial calls conditional on probes/preflight, and normal interactive Workbench pairing. It explicitly says HARNESS-02B is not authorized until the programme owner provides decisions. The proposed independent-evaluation rubric and value measures are added to document 39. Deployment/restarts remain separately gated. No approval or reservation was fabricated and no operation was run.

## HARNESS-02B owner authorization — 2026-12-04

The owner explicitly approved D1–D7, with conditions, in the supplied authorization preserved as [document 49](49-HARNESS-02B-OWNER-AUTHORIZATION.md), source attachment SHA-256 `2A9BDCF3D4BDD536DE91246B4BBA5AE359905F66E59406F8F9F6A96554F2F26F`. The scope is Candidate 2 / Chapter 17 / lines 387–400, the bounded educational sub-objective and rubric, two one-attempt passage-free probes, a `$3` application-side reservation plan within the `$5` ceiling, and four editorial calls after successful probes and operational preflight. Disclosure is conditional on qualification/preflight. Normal interactive pairing is approved in principle. Deployment, restarts and canonical manuscript edits remain separately gated. No funds have been reserved and no model call has been made under this authorization.

## HARNESS-02B live preflight source and runtime snapshot — 2026-12-04

Mission candidate preflight returned the expected fixed finding/report IDs and passage digest; `C:\books\harness\content\books\harness\17-chapter.md` independently matched `ca7fcd29f162acb7761aca8a54fe255f5b816b036d15e3d1fd99b5a2af8b591e`. Mission OpenAPI exposed `/api/harness/cultivation/reservations`. Read-only PostgreSQL inspection confirmed database `mc`, `transaction_read_only=on`, relevant `settings` / Work Outcome tables and migration 55. The live Mission D2 projection omitted the approved sub-objective and instead returned a generic six-item rubric.

Worker PID 27596 started before `src/factory.ts` was modified to load bounded result retention; its current route state remains unknown. Workbench PID 21212 predates current candidate-admission commit `1ced927`; its author-pairing config is disabled. Writer PID 42060 could not retrieve the recorded report (`CI_NOT_FOUND`). See document 39 for hashes, scoped blockers, activation sequence and rollback. No service, database, manuscript, reservation, or inference operation was changed by these checks.

Mission source update after owner authorization: D2 sub-objective and seven-criterion rubric now appear in the candidate scope, envelope digest, generator/evaluator prompts and metadata, with deterministic evaluator validation bound to the same rubric. Focused tests passed 12/12 plus 1/1 targeted case. The live process has not been restarted; this is an uncommitted working-tree change. Exact module hashes and test details are recorded in document 39.

The current Mission OpenAPI provides cultivation preflight and reservation provisioning only. `run_cultivation_lifecycle` has no production API/UI caller, and the authenticated Worker result-recovery getter is not connected to the coordinator. Document 39 records the required scoped integration and rollback before any dispatch.

## HARNESS-02B activation authorization source — 2026-12-04

Owner-supplied activation authorization is recorded verbatim in document 50; source attachment SHA-256 `E8A203E4496F2994C406C3D975B9D3821C904BD1D9D682441D7F7866DE08F5EF`. It authorizes scoped Mission integration and ACT-01–ACT-06, protected Worker retention, Mission/Worker restarts, normal interactive Workbench pairing, Writer report revalidation, focused qualification, then two route probes and conditionally four editorial calls. Six calls and `$3` reservation within `$5` remain hard bounds; no canonical edit, extra inference, unrelated changes, commit or push.
## HARNESS-02B Writer evidence recovery authorization — 2026-12-05

The owner supplied the exact authorization as attachment `68757416-7226-4403-a61c-b96a0ca4c188/Pasted text.txt`; it is preserved verbatim as [document 52](52-HARNESS-02B-WRITER-EVIDENCE-RECOVERY-AUTHORIZATION.md), SHA-256 `B81CB01CC8E51A81B7E60BF3591D6EBFD8071531C6FC6C83A85ED3357EFE10D5`. It authorizes bounded exact report recovery, otherwise a deterministic zero-inference successor, supported Work Outcome provisioning, and continuation under the recorded resource/execution restrictions. Exact original evidence was found and verified; no successor was needed.
## HARNESS-02B prospective provisioning authorization — 2026-12-05

The owner message authorizing scoped prospective Work Outcome provisioning and a `$5.00` investigation ceiling is preserved verbatim in [document 53](53-HARNESS-02B-PROSPECTIVE-PROVISIONING-AUTHORIZATION.md), SHA-256 `9FE9D1127E43768B858ADEBBD78C5BC6903F75A5C5C94EE81875120E6D9BCE2F`. It supplements documents 49, 50 and 52. Mission's prospective proposal and live verification are documented in [document 54](54-HARNESS-02B-PROSPECTIVE-PROVISIONING-REPORT.md).

## HARNESS-02B route-probe result — 2026-12-05

The owner's continuation instruction was executed through the authorized Mission coordinator. The first passage-free DeepSeek probe returned an unconfirmed requested model route and was persisted as unresolved; no retry or second probe occurred. The retained operational evidence, reservation state, preflight and stop disposition are in [document 55](55-HARNESS-02B-ROUTE-PROBE-FAILURE.md).


## HARNESS-02B recovered Worker response and parser defect — 2026-12-05

Document [56](56-HARNESS-02B-WORKER-ROUTE-FAILURE-INVESTIGATION.md) records the correlated Worker in-memory result and persistent usage-call record for the first probe. Worker reported successful execution and canonical model identity; Mission's parser compared the short `observed.model` alias with a full provider ID and falsely rejected the response. Document 55 is corrected by addendum, while the original `outcome_unresolved` Mission record is preserved. `/v1/executions` and Mission artifact recovery remain unavailable; the result was recovered via `/v1/jobs`, `/v1/work/{request_id}` and `/v1/models/calls`. Provider billing is unknown. No model retry or production correction occurred.


## HARNESS-02B evidence recovery report — 2026-12-05

[Document 67](67-HARNESS-02B-HISTORICAL-EVIDENCE-RECOVERY-DISPOSITION.md) records the bounded historical-evidence recovery and disposition C. It is an investigation report/recommendation, not an authorization to implement the suggested terminal-receipt retention architecture or resume the experiment.
