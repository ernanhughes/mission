# Applied Harness Engineering — current handoff

**Updated:** 2026-12-05 · **State:** HARNESS-02A-R1 remains accepted/closed; HARNESS-02B is stopped at route qualification after its first authorized passage-free probe failed to confirm the requested route. See [55](55-HARNESS-02B-ROUTE-PROBE-FAILURE.md). Do not dispatch the second probe, retry, fallback or editorial calls under the current run.

## Active work and governing authority

Programme: Applied Harness Engineering. The complete R1 commission and proposed book-purpose contract were recovered and verified against `SHA256SUMS.txt` on 2026-12-04. The programme owner approved the R1 implementation commission and confirmed the book-purpose contract on 2026-12-04. R1 was subsequently accepted and closed at synthetic isolated scope in document 47. See recovery event [31](31-HARNESS-02A-R1-SOURCE-RECOVERY.md), [26](26-HARNESS-02A-R1-COMMISSION.md) and [27](27-HARNESS-BOOK-PURPOSE.md). Current HARNESS-02B authority is recorded in [49](49-HARNESS-02B-OWNER-AUTHORIZATION.md) and [50](50-HARNESS-02B-ACTIVATION-AUTHORIZATION.md). Earlier “not approved” statements below are historical snapshots superseded by those records.

## Completed evidence

- HARNESS-00/01 planning package exists through document 24.
- HARNESS-02A source work from the previous authorized stage exists in Mission: read-only three-project profile endpoint; candidate-only gate for the Harness book; Mission Harness UI; focused tests.
- Writer's `harness` project entry is present in `C:\Projects\writer\config\web\projects.yaml`, training disabled. The exact diff is attributable to HARNESS-02A and was verified against the file.
- Writer report `edit-20261204T005824203220Z-2fddb251c810` covers the registered original 30-chapter corpus, source revision `b27b6a5`, fingerprint `2fddb251c810768e32830a9bdd98bae0ee80c8e34f8545b0f761ca76753b0138`. A read-only Writer status check returned `NEEDS_REVIEW`, `stale: false`. It does not cover unregistered `edition-2/` drafts.
- Mission H6 remains unsuitable for chapter work: free/local-only route restriction, no bounded chapter context, no isolated candidate workspace. Workbench Chapter Improve reports disabled because author pairing is disabled.
- Production Mission on port 8790 and the core services were healthy in `mc status`. Port 8791 had no listening socket; its expected shutdown was not changed.
- No inference, book passage disclosure, canonical manuscript edit, service restart, commit or push occurred in this context-reconciliation stage.

## R1 work completed in the current engineering pass

- Recorded the owner-confirmed book purpose as a versioned runtime projection with provenance and objective alignment; added candidate-specific deterministic bindings to the frozen Writer report, exact finding, source digest and approved objective.
- Updated Mission's project-understanding response to expose confirmed Harness book purpose. Project authorization resolves exact registered IDs and rejects ambiguous basename identity.
- Added structured fail-closed handling for known pre-dispatch H6 gate/envelope/Worker preflight failures. The generic `/api/harness/executions` authorization was not relaxed.
- Corrected Harness UI outcome classification for known pre-dispatch rejection, duplicate submission requiring inspection, and genuinely uncertain post-dispatch state.
- Prepared a three-candidate shortlist and a Worker/Workbench preflight. Workbench author pairing is disabled; it remains a blocker and was not enabled or bypassed.
- Added deterministic R1 tests and a long-test annotation for the browser-driven Harness UI test. The isolated frontend submission-outcome suite passes 2/2 (0.78s); Python `compileall` succeeds. `git diff --check` reports only Git's existing LF-to-CRLF working-tree warnings.
- Added `POST /api/harness/cultivation/preflight`, a read-only source binding check over fixed candidate IDs and exact Mission-registered Harness roots. It rejects stale/ambiguous sources, returns no passage text, and cannot dispatch. Details are in [35](35-HARNESS-02A-R1-SOURCE-PREFLIGHT.md).
- Added `backend/mission_control/harness_cultivation.py`, a typed private Worker payload builder and structured-response validator. It binds exact verified source bytes and the candidate's fixed line range to purpose, finding/report identities, objective/rubric and opaque correlation references. It does not dispatch; its authorization reference is syntactically checked but not Work Envelope-verified.
- Added a deterministic adapter from one validated alternative to Writer's existing `writer.editorial-candidate-request/1` request. It uses Writer's registered content-relative chapter path and binds the exact normalized source span, Writer finding/report, Worker request and alternative identity. It makes no HTTP call. Writer's existing immutable receipt API/store is the correct durable owner; see [36](36-HARNESS-02A-R1-WRITER-HANDOFF.md).
- Added `resolve_active_cultivation_envelope`, which queries Mission's server-owned EnvelopeService and verifies active state, programme/stage, objective, finding, policy and the exact fixed-scope commission digest. It does not authorize dispatch and is not yet wired to an HTTP orchestration route.
- Read-only source review found Writer already exposes POST/GET editorial-candidate validation endpoints backed by its immutable receipt store. Workbench's Chapter Improve interface is separate and requires both paired author authority and PostgreSQL; its current config reports owner pairing disabled. No Writer or Workbench files or runtime settings were changed.
- Latest focused backend rerun: `backend/tests/test_harness_book_purpose.py` 12 passed (0.23s); Python `compileall` succeeds. Tests cover preflight, stale/missing/ambiguous sources, exact Worker/Writer request-span bindings, active Work Envelope scope/digest validation, private/resource limits and rejection of altered protected content.
- Read-only Mission registry evidence confirms the exact `harness` project and `C:\books\harness` repository root. The source verifier reports exact frozen digest matches for candidates 06, 17 and 27. This verifies candidate freshness; it is not an HTTP exercise of the new route because production Mission was not restarted.
- Read-only Worker catalogue/preflight recheck confirms the configured private DeepSeek/Luna routes and `attempts_per_route: 1`, but both current preflights say `PROCEED_WITH_UNKNOWN_STATE` with quota unobserved. No discovery or inference was run; account admissibility remains unknown. The generation output allowance was revised to 1,200 tokens for three alternatives; updated estimate remains far below the $5 cap in document 33.
- Integrated REIN-UI-03 and AR-06 as evidence inputs in [34](34-REIN-AR06-ENGINEERING-INPUTS.md). REIN's observation/deep-assessment/current-revision/independent-verification dimensions remain distinct; AR-06's root cause remains unconfirmed.

## Repository baseline

| Repository | Branch / revision | Working tree | Handling |
|---|---|---|---|
| Mission | `main` / `9c06a62` | 14 dirty entries at latest check (13 modified, 1 new R1 document) | Preserve; includes this R1 work and any concurrent work |
| Writer | `main` / `4347ff10c` | clean | Read-only source review; no files changed |
| Workbench | `main` / `d56221b` | clean | Read-only source review; pairing remains disabled in runtime |
| Worker | `main` / `b588d80` | clean | No changes |
| Harness book | `main` / `25f0a4e` | 53 untracked entries | Preserve; outside the registered original corpus and not created here |

The current Mission count includes the pre-existing R1 changes and documents updated in this resumed pass; it is an observation, not an authorship assignment. The Workbench and Writer branches advanced since the prior handoff, and their current working trees are clean. The book's untracked corpus remains outside the registered original 30-chapter baseline. Earlier repository observations are retained in `SOURCE-REGISTRY.md` as historical snapshots.

## R1 authorization boundary

R1 permits deterministic implementation, focused tests and a candidate shortlist. It does not permit model inference, manuscript-passage disclosure to a model, production service restart/deployment, canonical manuscript edits, HARNESS-02B, commit or push. Preserve all unrelated dirty state. The registered original 30-chapter corpus remains the initial target; edition-2 drafts are not selected or promoted.

## Restrictions for the next agent

- R1 and the book purpose are now authorized, so deterministic implementation and focused tests may proceed. Do not use Worker for inference, disclose book passages to a model, restart services, alter canonical book files, or begin HARNESS-02B.
- Do not edit or promote the untracked `edition-2/` content based on the R1 summary.
- Do not change REIN or AR-06 implementation, dispatch pending actions, or touch Workbench's dirty launcher file. Documentation may incorporate accepted evidence under document 34.
- Do not mark the missing review CH02-F01–F08 accepted or resolved; only their IDs are known.
- Keep the $5 investigation cap and Worker-only route rules from [OWNER-DIRECTION.md](OWNER-DIRECTION.md).

## Historical next actions — superseded by document 37

The following list records the prior coordinator milestone's next steps. It is superseded by the owner-approved supplementary commission [37](37-HARNESS-02A-R1-PRODUCTION-BOUNDARY-COMMISSION.md) and its current implementation/review disposition [38](38-HARNESS-02A-R1-LIFECYCLE-REVIEW-DISPOSITION.md). Do not use this historical list as the current work order.

1. Add the R1 deterministic orchestration contract and mocked lifecycle tests for verified envelope identity, Worker request/response, Writer receipt creation/retrieval, Workbench handoff, evidence correlation and stale/duplicate/unknown/lost-output failures. Keep all external execution behind existing authorization gates.
2. Connect live Worker dispatch only after the separate HARNESS-02B approval boundary is satisfied; keep the generic H6 gate unchanged.
3. Keep Workbench author pairing as an operational blocker; no bypass or service restart is permitted.
4. Preserve document 33's route and cost plan; no inference or passage disclosure until the separate approval boundary is met.
5. Obtain the required independent source review when available. This item is retained as historical; the current review status is in document 38.

## HARNESS-02A-R1 lifecycle progress — 2026-12-04

- The deterministic coordinator is now implemented in `backend/mission_control/harness_cultivation.py`. It verifies current source and the authoritative active envelope, then requires a separate HARNESS-02B authorization port before making a single Worker dispatch.
- After dispatch, it validates the structured three-candidate result, requires Writer's durable exact-source receipt for each candidate, retrieves the receipt and verifies current-source freshness plus deterministic PASS gates, then calls the Workbench service-candidate admission boundary. Success means pending proposals exist; it does not mean semantic quality was independently established, author approval was given, or the manuscript was changed.
- Workbench's existing service-candidates route now accepts an additive `mission_cultivation` provenance shape. It keeps the legacy ALIVE mode, records Mission's source/envelope/finding and Writer receipt references, and does not invent a critique record. Workbench still owns exact current paragraph binding and human approval/application controls.
- Tests use synthetic source bytes and injected service substitutes. Mission lifecycle and book-purpose tests pass 20/20 in 0.59s; three directly targeted Workbench admission cases pass in 4.36s process time, including the long-marked new-provenance case and legacy ALIVE/service-boundary regressions. These never dispatch a real Worker request or call production Writer/Workbench.
- The domain coordinator remains an injected service, not an exposed Mission UI/API action. No production HARNESS-02B authorization/reservation provider is present. The injected authorization verifier must confirm separate approval and a persisted reservation/estimate within the $5 investigation ceiling; until those exist, there is no production dispatch path.
- Writer's exact-candidate-validation test has been verified at 5 passed in 1.41s. Its no-install PowerShell invocation is documented in Writer's `docs/development/testing.md`.
- No production restart, model call, passage disclosure, manuscript modification, or git commit/push command was issued by this work. Mission HEAD was observed advancing from `9c06a62` through `85ad9cf` to `5a01cb3` (`origin/main` matched `5a01cb3`) during the task; the source of those concurrent revisions is unknown. Additional current changes remain uncommitted. Independent review remains outstanding, so R1 stays in progress.

## Historical supplementary lifecycle review — superseded by document 47

Document [38](38-HARNESS-02A-R1-LIFECYCLE-REVIEW-DISPOSITION.md) supersedes earlier lifecycle progress where they conflict. Mission now claims each approved exact-scope submission in the existing `WoExecutionLink` table and consumes/settles a pre-provisioned per-investigation reservation in the existing `Setting` store; retries do not dispatch again. Independent review confirms settlement binds the Worker cost/usage digest, while raw evidence recovery and ambiguous Worker-result reconciliation remain open. Lifecycle learning retrieval uses the authoritative project/objective identity; nonmatching objectives receive no other objective's outcome, but the workflow still does not persist its own outcome record. A Luna evaluator request contract verifies a successful Worker result, derives the prior model identity from its observed DeepSeek evidence, and binds the exact candidate digest/output; synthetic coverage exists, but lifecycle dispatch, authorized budget, durable assessment and Workbench linkage remain open. Other major gates remain: no production authorization/reservation issuance path, Worker response recovery after restart, and a full actual cross-application fixture. The service caller header is a non-cryptographic loopback boundary. R1 remains open and no 02B or live execution is authorized. See [39](39-HARNESS-02B-OPERATIONAL-DECISION-PACKAGE.md) for a proposal only and [40](40-HARNESS-ENGINEERING-FEEDBACK-PACKET.md) for research lessons.

## Historical operational integration closure direction

The owner supplied the focused closure instruction in [document 41](41-HARNESS-02A-R1-OPERATIONAL-INTEGRATION-CLOSURE.md), SHA-256 `ACD3467906EAD38C4447229E741433B972821CC5EC009C32BB2793FEFDDE3A28`. Priority 1 is qualified in [document 42](42-HARNESS-02A-R1-INTEGRATION-QUALIFICATION.md): Mission, Writer and Workbench actual owner paths interoperate in an isolated synthetic fixture with durable receipt/proposal recovery and unchanged source. Priority 2's audit and bounded fail-safe are in [document 43](43-HARNESS-02A-R1-WORKER-RESULT-RECOVERY.md). Worker has no durable private response recovery path: complete results live in memory, while its optional execution ledger is digest/metadata-only. Mission now marks ambiguous dispatch/response failures `outcome_unresolved`, keeps the reservation claimed, and prevents duplicate dispatch. The combined focused run passes 37/37 in 22.19s. This is only the terminal fallback; successful Worker result recovery after Mission/Worker process loss remains open pending an explicit bounded Worker retention contract. Continue with Priority 3: connect the synthetic evaluator lifecycle, then isolated authorization/reservation provisioning, evidence-linked outcome learning and final independent review. No HARNESS-02B authorization, live inference, production action, manuscript edit, commit or push is implied.

The programme owner supplied a focused continuation in [document 44](44-HARNESS-02A-R1-CONTINUE-INTEGRATION-CLOSURE.md), SHA-256 `7A952AF9CC1B40D20BCE1521F810DF306B2899902DBCE79CFA5E8CE142FCCF58`. It accepts documents 42 and 43 within their demonstrated scope and continues the existing R1, without creating a new stage. Next work is Worker-owned opt-in result recovery, deterministic request preparation before dispatch claim, three separate synthetic evaluator invocations under a revised bounded plan, exact Workbench assessment provenance, isolated authorization/reservation provisioning and evidence-linked outcome learning. Expand the existing fixture and obtain focused final review. Restrictions remain unchanged: no live inference, production approval/reservation, production application write/restart, manuscript disclosure/edit, pairing bypass, unrelated programme work, commit or push. HARNESS-02B remains unauthorized.

## HARNESS-02A-R1 final engineering closure commission

The owner supplied the final closure assessment/commission in [document 46](46-HARNESS-02A-R1-FINAL-ENGINEERING-CLOSURE-COMMISSION.md), SHA-256 `E50A09527288D489EACEDA1AB9BD96467E3E298A0B7F2D6127612CD678B93F9A`. It accepts document 45's bounded work and authorizes continued R1 engineering toward one consolidated closure. The commission adds integrated evaluator dispatch/recovery, synthetic owner authorization and separate reservations, automatic workflow-outcome persistence, an actual isolated Mission/Worker/Writer/Workbench fixture, explicit route-qualification resource planning and a minimal fail-closed operator interaction. No live inference, production approval/reservation, service operation, manuscript change, commit or push is authorized. Stop before HARNESS-02B; do not begin HARNESS-03. Document 46 is the controlling continuation; it does not supersede prior restrictions.

## HARNESS-02A-R1 final engineering closure — current handoff

Document [47](47-HARNESS-02A-R1-FINAL-ENGINEERING-CLOSURE-REPORT.md) records the consolidated isolated lifecycle. The fixture uses actual Mission `EnvelopeService` and temporary SQLite persistence, actual Worker HTTP/retention with a deterministic synthetic provider, actual Writer API/receipt storage with deterministic validation substituted, and actual Workbench API/parser/pending proposal storage. Generation and three evaluator results were recovered after Worker process restart without redispatch; four claims/reservations settled; three candidate-bound assessments reached pending Workbench proposals; and the lifecycle automatically persisted and retrieved a digest-checked objective-scoped synthetic outcome. Mission-focused suites passed 40/40, plus 2 evaluator-state cases; Worker tests passed 19/19 and typecheck; Workbench admission passed 13/13; Harness UI passed 13/13. See report 47 for warnings and exact boundaries.

The operator view remains fail-closed and provides only read-only source preflight. It displays the selected educational objective/finding after preflight. The proposed six-call plan consists of two live Worker route-admission probes with synthetic, passage-free inputs plus one generation and three evaluations, estimated at `$0.0039336` from dated rates. The proposed `$2.00` reservation covers editorial calls; two probes are separately estimated at `$0.0008736` and would need explicit bounded reservation within the `$5` investigation ceiling. No live route check, model call, production approval/reservation, restart, deployment, passage disclosure or manuscript write occurred.

Independent review identified an unexposed owner reservation provisioning path and evaluator route/policy attribution gaps. Mission now exposes `POST /api/harness/cultivation/reservations`, which provisions only from an existing recorded human-approved exact-scope proposal/envelope and cannot approve or dispatch. Review closed this server/API criterion. Route/policy claims are matched to the coordinator request, bound into the claim digest, and persisted accurately; the integrated fixture asserts one generator and three evaluator records.

The opt-in PostgreSQL test passed **1/1** against a disposable PostgreSQL 17 container bound to loopback with database name `mc_test`. The test confirmed the fixture's database identity, raced distinct submissions against one reservation, claimed distinct reservations concurrently, and settled four `$1.25` reservations concurrently to exactly `$5.00`. Provider billing remained unknown. The `--rm` container was stopped after the test and Docker Desktop was returned to its prior stopped state. Independent review confirmed the execution and found no remaining R1 engineering gap. **HARNESS-02A-R1 engineering is accepted and closed at synthetic isolated scope; HARNESS-02B remains NOT APPROVED.** Preserve all dirty worktrees; no commit or push.

## HARNESS-02B operational decision preparation — 2026-12-04

Read-only preparation revalidated Candidate 2's Chapter 17 source and Writer finding; Mission confirmed project identity and its candidate-only source preflight; core applications reported healthy; Worker route preflights remain `PROCEED_WITH_UNKNOWN_STATE` with authentication/quota/admissibility unknown and no cached availability; Workbench Chapter Improve remains disabled because owner pairing is off. Mission's fixed objective is “How to recover from failures”; the owner has now approved the bounded sub-objective. Catalogue rates remain dated 2026-11-08. The approved six-call estimate is `$0.0039336` with a `$3.00` application reservation plan under the `$5.00` ceiling; nothing has yet been reserved or run. Before any probe, verify the deployed implementations, DB/auth mechanisms, Worker retention/recovery, Workbench path, refreshed estimates and request binding. If activation/configuration/deployment/restart is needed, stop for a separate decision. No model call, reservation, deployment, restart, pairing change, manuscript disclosure/edit, commit or push has occurred; the only POST was Mission's read-only candidate preflight.

## HARNESS-02B operational decision review — 2026-12-04

The owner-supplied review is preserved verbatim in [document 48](48-HARNESS-02B-OPERATIONAL-DECISION-REVIEW.md), SHA-256 `26C65FE188610199E2CEFB84E5D7027AE09E9B083AFB067E2236C66355104102`. Its evaluator rubric and practical-value measures are incorporated in document 39. The later explicit owner authorization is preserved in [document 49](49-HARNESS-02B-OWNER-AUTHORIZATION.md), SHA-256 `2A9BDCF3D4BDD536DE91246B4BBA5AE359905F66E59406F8F9F6A96554F2F26F`; it approves D1–D7 with conditions. Probe execution waits for operational preflight; disclosure/editorial calls wait for successful probes and operational preflight. Deployment, restarts and canonical edits remain separately gated.

## Historical HARNESS-02A-R1 continuation implementation snapshot

Document [45](45-HARNESS-02A-R1-INTEGRATION-CONTINUATION-IMPLEMENTATION.md) records work completed against the continuation. F11 is implemented: request construction and source/authorization revalidation precede the durable claim, and the synthetic request failure leaves no claim. Worker has a disabled-by-default opt-in result cache with 24-hour TTL, 2 MiB artifact limit, 20-item/20-MiB capacity, exact operation/authorization/reservation identity, result digest, and keyed loopback retrieval. Mission resumes a matching duplicate claim from the retained result without redispatch; unresolved state and reservation remain when recovery is unavailable. F13 accepts completed candidate-bound assessment provenance in Workbench, though no evaluation was run.

The outcome-learning record now contains a clearly synthetic, objective-scoped recovery outcome. Mission's GET-only Worker result adapter is unit-tested and now participates in the combined recovery fixture through a synthetic HTTP transport; it accepts literal loopback IPs only and binds request, operation, authorization and reservation identities. Latest focused checks: Mission adapter/lifecycle/Work Outcome suites 28, combined adapter → actual temporary Writer/Workbench APIs and stores 4. The Worker cache and keyed GET route are tested separately against an in-process Worker server; the combined fixture still does not connect to that actual Worker server. F12's three evaluator dispatches and separate reservations, production authorization/reservation provisioning, a single fixture using actual Worker HTTP plus Writer/Workbench stores, and independent final review remain open. The proposed allocation is four actual calls (one generation plus three evaluations), with a dated allowance-equivalent estimate of $0.003060 and proposed $2 reservation; neither the calls nor reservation are authorized/provisioned. No live inference, production operation, manuscript write, commit or push occurred. Current route/quota is unknown.

## Historical HARNESS-02B live preflight — 2026-12-04 (superseded)

Owner authorization is complete, but live execution remains blocked. Current read-only checks verified the selected source hash and Mission's reservation route, but the live Mission preflight omits the approved D2 sub-objective and seven-item rubric. Worker predates the code that adds bounded result retention; current route admissibility, authentication, quota and availability are unknown. Workbench author pairing is disabled and requires an interactive terminal. Writer's live lookup returned `CI_NOT_FOUND` for the recorded report, so its currentness remains unverified. The read-only database check confirmed the expected authorization tables and migration 55; no reservation or other database write was made.

Document 39 contains the activation/rollback decision. The separate-approval stop in that historical snapshot was superseded by document 50 for its specifically listed implementation and lifecycle operations. No inference, reservation, disclosure, application write, manuscript change, commit or push occurred in that preflight.

A narrow D2 correction is now present in Mission's working tree: preflight, Work Envelope digest, generator/evaluator prompts and metadata all bind the approved sub-objective and seven criteria. Focused synthetic verification passed 12/12 book-purpose checks and 1/1 selected evaluator-lifecycle check; the rest of the long-marked lifecycle module was deliberately not run. The live Mission process has not restarted and still exposes the prior generic rubric. This correction is uncommitted; no commit/push was made.

At that historical snapshot, Mission OpenAPI lacked a 02B dispatch action and the existing lifecycle had no production caller. Document 50 later authorized that scoped coordinator/recovery integration and required service restarts; implementation is tracked in the current activation section below.

## HARNESS-02B activation authorization — 2026-12-04

Document [50](50-HARNESS-02B-ACTIVATION-AUTHORIZATION.md) preserves the owner’s approval to execute document 39’s activation/rollback scope and ACT-01–ACT-06 corrections. The approval includes Mission coordinator/recovery wiring, protected Worker retention, Mission and Worker restarts, interactive Workbench pairing, and supported Writer report revalidation. Probe execution remains conditional on preflight; editorial calls remain conditional on probe success. No further inference, canonical manuscript change, commit or push is authorized.
# HARNESS-02B activation in progress — 2026-12-04

Owner authorization is recorded in [50-HARNESS-02B-ACTIVATION-AUTHORIZATION.md](50-HARNESS-02B-ACTIVATION-AUTHORIZATION.md). It supersedes earlier separate-approval wording only for the specified implementation and lifecycle operations. Do not request the same authorization again.

Historical statements above that say HARNESS-02B was “NOT APPROVED,” that separate activation approval is required, or that Mission lacks the approved D2 projection are superseded by documents 49–50 and the later live preflight. The current projection includes the objective, approved sub-objective and all seven rubric criteria.

Completed in the working tree: ACT-01–ACT-05; Worker non-secret retention readiness signal; user-bound DPAPI secret provisioning and per-process environment injection. Verification: Mission focused suites 55/55 plus Ruff; Worker focused suites 22/22 plus typecheck. Worker and Mission were restarted through the managed lifecycle launcher. Worker health confirms retention enabled, and Mission catalogue confirms its retrieval client is configured.

The Mission API now exposes identity-only `POST /api/harness/cultivation/probes`, `POST /api/harness/cultivation/execute`, and `GET /api/harness/cultivation/status`; these requests do not accept caller-provided passage text, model route, authority grant, reservation, or app endpoints. Production runtime wiring is active. The six-operation reservation plan is accepted only with one synthetic probe per route, one generation, three evaluations, and exactly `$0.50` reserved per operation (`$3.00` total). Worker result recovery is configured. Writer's exact report remains absent from its configured store; see [document 51](51-HARNESS-02B-WRITER-REPORT-TRACE.md). No reservation/model call/manuscript change/commit/push has occurred.

The production runtime is composed during Mission startup from Work Outcome authorization/reservation services, the loopback Worker endpoint and retained-result getter, Writer's candidate-validation/receipt routes, and Workbench's pending-candidate route. Its pre-dispatch gate requires both recorded passage-free route probes, current Writer report retrieval, active Workbench author-pairing configuration, and recovery readiness; unresolved gates return `dispatch_attempts: 0`. Mission API test: 1 passed, exercising the route into the existing coordinator and proving missing authorization does not dispatch. Work Outcome authorizer regression: 1 passed for a missing active envelope. Cross-application synthetic fixture: 4 passed using actual temporary Writer and Workbench APIs/stores plus synthetic Worker results. Focused Ruff and Python compilation checks passed. The focused fixture ran with the Workbench virtual environment because Mission's venv lacks Workbench's `pyzmq` dependency; no dependency was installed.

Live activation: Mission is healthy as PID 50604 after managed restart. OpenAPI includes the probe, execute and status routes. Live preflight returns the approved objective, bounded sub-objective and all seven criteria, with dispatch still false. Live status reports the production coordinator, probe runner and Worker recovery getter configured; Worker retention is enabled. Route qualification is not recorded. Read-only Work Outcome queries show zero Harness episodes and zero approved Harness proposals; the app therefore has no active envelope, approval event or six-operation reservation plan. The six-operation reservation interface is implemented but nothing is provisioned. The exact Writer report is absent from the configured report store and Workbench author pairing is disabled. No model call was made.

A guarded live call to `POST /api/harness/cultivation/probes` returned `blocked_operational_preflight`, blocker `approved_writer_report_unavailable`, and `dispatch_attempts: 0`. It did not claim or consume a reservation and did not contact Worker for inference.

## Remaining owner-only Workbench pairing action

After the Work Outcome records and exact Writer report are restored/revalidated, the owner can perform the normal pairing flow from an interactive PowerShell. Do not share the one-use code:

```powershell
D:\tools\mc.bat stop workbench
Set-Location C:\Projects\workbench
.\workbench.cmd --author-decisions
```

Open `http://127.0.0.1:7420/` and complete pairing locally, then keep the interactive process open for the pairing flow as directed by the Workbench UI.

Workbench's managed service is restored and healthy. Its interactive pairing is still disabled. The `workbench.cmd` launcher fix is in `C:\Projects\workbench\workbench.cmd`; it now uses `WORKBENCH_REPOSITORY` for the Python environment while preserving `WORKBENCH_HOME` as the data directory. `workbench.cmd --help` passes. The owner must start `workbench.cmd --author-decisions` from their own interactive PowerShell and complete the one-use local pairing there; no pairing was completed in the agent session.

## HARNESS-02B handoff update — 2026-12-05

Writer evidence recovery is complete. Document 52 preserves the exact owner authorization; document 51 records verification of the original report through Writer's supported API, including the report digest, fingerprint, approved finding and unchanged passage binding. The prior lookup used the wrong Writer domain. No successor audit or model call was needed.

Continue directly with supported Work Outcome record provisioning. Do not fabricate an owner approval event; if a genuine approval transaction is required, prepare it and present that exact action through Mission's normal interface. Then complete normal interactive Workbench pairing locally using the instructions above. Only after these prerequisites pass may the two approved passage-free probes run. Stop on any failed or unresolved probe. Four editorial calls remain conditional on successful probes and preflight. Preserve the six-call/$3 reservation/$5 ceiling limits, no retry/fallback, no canonical edit, no commit/push, and no HARNESS-03.

**Immediate Work Outcome blocker:** Under document 52, the project-only `harness → reconstruct` policy was set for 30 days and deterministic reconstruction completed (`d76e03cbda644c41`, 5 episodes, 30 associations, 0 model calls/cost). The results are real session chains/unresolved activity, not the exact investigation episode. Mission has no direct supported episode/objective creation endpoint, and the available deterministic objective extraction applies only to `task` episodes; no investigation objective, proposal, approval, active envelope or reservation exists. Do not repurpose the unrelated reconstructed episodes or fabricate approval. This requires an authorized implementation of the missing supported provisioning path before Workbench pairing or any model call. Keep semantic/scheduled evaluation disabled.

Mission's Writer gate previously called the wrong Writer domain. The read-only adapter now queries `/api/editing/chapter` and requires the recorded report identity, current chapter source hash, finding ID and approved lines. Mission restarted as PID `51996` and is healthy/ready. Read-only Mission status still shows `dispatch_enabled: false`, no Work Outcome approval/envelope/reservation, and no route qualification. It still labels Writer `revalidation_required` pending the operational preflight; no probe was run to trigger that gate.
# HARNESS-02B current handoff — 2026-12-05

Document [55 — Route probe failure and stop record](55-HARNESS-02B-ROUTE-PROBE-FAILURE.md) supersedes the pending-state snapshot below. Mission verified the human approval event and unchanged version-1 scope hash, created the exact active envelope and provisioned six reservations totaling `$3.00`. Preflight passed. The first DeepSeek probe reached Worker once, but Worker did not confirm the requested route; Mission persisted an unresolved result and disallows retry. The Luna probe and four editorial calls were not dispatched. Route qualification remains absent. No passage was disclosed, no editorial artifacts were produced and no manuscript was changed. The Workbench session is left running as paired per the owner's report; no model was invoked there.

The probe's `$0.50` reservation is claimed and unresolved; the other five reservations remain reserved until expiry. Provider billing and actual model identity are unknown because Worker's local execution ledger endpoint returned 404. Treat the investigation as stopped at the authorized failure condition. No additional inference, retry, fallback, commit/push or HARNESS-03 is authorized by this run.

### Historical pending-state snapshot

The authorized prospective record now exists in Mission:

- Episode: `ep:prospective:c7c59fc9e738641141b4bc78`
- Objective: `obj:prospective:c7c59fc9e738641141b4bc78`
- Imported Writer finding: `wf:imported:c7c59fc9e738641141b4bc78`
- Pending proposal: `wp:prospective:c7c59fc9e738641141b4bc78` (`ready_for_review`, v1)

The five reconstructed episodes remain unchanged. Exact Writer report and source preflight pass. Mission is healthy/ready. No owner approval event, envelope, reservation, probe, editorial call or spend exists. `GET /api/harness/cultivation/status` reports Workbench pairing as `owner_action_required`, route qualification `not_recorded`, and `dispatch_enabled: false`.

**Owner action:** Open Mission → Activity → Work Evaluation → Proposals; inspect the item above, enter your own actor name and decision reason, then use “Approve (human, version-pinned)” only if the exact scope is acceptable. Approval is not execution. Then complete the normal interactive Workbench author-pairing process using the instructions earlier in this handoff. Do not start a probe until those owner steps and the remaining operational preflight are complete. Full evidence is in document 54.
# HARNESS-02B current handoff — 2026-12-05

Document [56 — Worker route failure investigation](56-HARNESS-02B-WORKER-ROUTE-FAILURE-INVESTIGATION.md) corrects the interpretation in [document 55](55-HARNESS-02B-ROUTE-PROBE-FAILURE.md). Worker completed the first synthetic `default_deepseek_go` probe and returned `{"probe":"ready"}` with canonical identity `opencode-go/deepseek-v4.1-flash`. Mission rejected the Worker response because it compared the full configured ID to Worker’s short `observed.model` field instead of canonical `observed.id`. Mission's execution is still `outcome_unresolved`; route qualification was not recorded. Preserve that state and do not retry or settle/release its reservation.

The Worker usage estimate was `$0.00004065`; provider billing remains unknown. The first `$0.50` reservation is claimed against the unresolved Mission execution; the other five reservations were reserved in the execution snapshot. No second probe, editorial call, fallback, manuscript operation, service/config change, commit or push occurred. No alternatives, Writer receipts, assessments, Workbench proposals or cultivation outcome were produced. This investigation authorizes no model retry or production correction.

### Historical pending-state snapshot

## HARNESS-02B investigation disposition

Document [58 — Failed Worker route investigation disposition](58-HARNESS-02B-INVESTIGATION-DISPOSITION.md) confirms the validator mismatch and records the later document-57 correction/reconciliation chronology. Worker evidence shows a successful response, but Mission route qualification remains unrecorded. Provider billing remains unknown. Five reservations were last observed reserved with expiry at 2026-12-05 03:08:16Z; expiry grants no dispatch authority. No retry, Luna probe, editorial call or continuation is authorized.

## HARNESS-02B operational continuation — 2026-12-05

Owner authorization 59 is recorded. The recovered DeepSeek response passes Mission's corrected validator, but the current supported Mission probe endpoint always dispatches both DeepSeek and Luna; it cannot re-use the recovered DeepSeek result and dispatch Luna alone. To honor the explicit no-repeat rule, continuation stopped before any new model call or reservation change. Details and the exact code-level blocker are in [document 60](60-HARNESS-02B-OPERATIONAL-CONTINUATION-REPORT.md). Route qualification remains unrecorded; no editorial work occurred.

## HARNESS-02B latest operational handoff — 2026-12-05

Document [62 — State-aware route continuation report](62-HARNESS-02B-STATE-AWARE-ROUTE-QUALIFICATION-REPORT.md) is the current operational result and supersedes the earlier pending continuation note. Mission is healthy/ready as PID `47040`; Worker and Writer are healthy/ready; Workbench remains healthy/ready as the existing manual session on port 7420 with Chapter Improve enabled. Exact owner approval, active envelope, Chapter 17 source and current Writer finding were revalidated. The recovered DeepSeek result was validated and reused without another request.

The single authorized Luna passage-free probe was submitted once and blocked by Worker policy `independence_unavailable`: the evaluator policy requires a prior observed family, while the probe has none. Worker made zero provider attempts and the usage ledger has no call for the request. Mission retained that operation as unresolved; stop here. Route qualification is absent; the four editorial calls did not run. No retry, fallback, passage disclosure, manuscript change, commit, push or HARNESS-03.

## Current HARNESS-02B handoff — 2026-12-05 11:52 UTC

Read [document 64](64-HARNESS-02B-WORKER-POLICY-INTEGRATION-INVESTIGATION-REPORT.md) before further work. It identifies the Worker policy branch, Mission's omitted `worker_prior`, the supported family-evidence path, pre-dispatch outcome misclassification, and the lack of a safe claimed-reservation successor. The owner-supplied scope is investigation and proposal only. Do not implement, change Worker policy, run tests, send a Worker request, alter reservations, restart services, disclose manuscript text, perform editorial work, commit, or push under that commission.

At the last status check, all five core services were stopped and Mission's API was unreachable. The reservation plan expired at `2026-12-05T03:08:16Z`; no live DB state was available from the stopped service. Route qualification remains incomplete. Any next step needs explicit authorization covering the exact Mission corrections and any future route-only operation; passage disclosure and the four editorial calls require separate explicit authorization.

## HARNESS-02B policy integration continuation — stop at preflight

Follow document [66](66-HARNESS-02B-POLICY-INTEGRATION-COMPLETION-REPORT.md). The authorized Mission corrections and deterministic qualification passed, and all five core services are healthy under managed lifecycle. The live Workbench config is disabled because owner pairing is not active; its documented requirement is interactive `--author-decisions`. The exact historical blocked Luna request is no longer available from Worker's request endpoint (404), and Worker retention does not store policy-blocked responses. Do not reconcile/release that claim, provision a successor, or call Worker until both prerequisites and the remaining freshness gates are resolved. No new inference or editorial operation occurred. The existing document-65 authorization remains in force within its explicit limits.


## HARNESS-02B — bounded recovery disposition

Document [67 — Historical evidence recovery disposition](67-HARNESS-02B-HISTORICAL-EVIDENCE-RECOVERY-DISPOSITION.md) is the latest record. The exact Luna blocked result was not recoverable from the authenticated getter, current Worker jobs, readable execution ledger, usage record, Mission reconciliation settings, targeted logs/artifact stores or identified backup locations. **Disposition C**: no authoritative digest-bound evidence exists to reconcile the original claim. Leave the Mission execution unresolved and do not release or replace its reservation from inference. The existing DeepSeek response and usage files match Mission’s reconciliation digests and are currently fresh, but this alone does not qualify the route. Current Mission status says `route_qualification: not_recorded`, `dispatch_enabled: false`; Writer and Workbench both require revalidation, and Workbench pairing is disabled pending interactive `--author-decisions`. The six-operation plan is recorded but the original probe reservation expired; do not treat expiry as release. No further recovery within the bounded search, submission, pairing, reservation change, manuscript operation, service restart, commit or push is authorized. Any new experiment or retention implementation needs a separate commission.
