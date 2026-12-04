# 16 — Programme status

**Current stage:** HARNESS-02A-R1 implementation · **Date:** 2026-12-04
**State:** Owner approved the recovered 17-section R1 commission and confirmed the proposed book-purpose contract on 2026-12-04. Engineering is authorized within R1. Model inference, manuscript disclosure, production restart, canonical manuscript modification and HARNESS-02B remain separately gated. See `CURRENT-HANDOFF.md` and recovery event 31.

## HARNESS-02A-R1 continuation snapshot — 2026-12-04

Document 45 records the bounded follow-up after the owner-supplied continuation in document 44. Request construction and source/authorization revalidation now precede the durable dispatch claim. Worker has an opt-in, keyed loopback retention capability with fixed size, count, total-capacity and TTL limits; Mission can recover an exact retained result and continue a duplicate claim without redispatch. Workbench can retain a candidate-bound independent-assessment provenance record. Focused Mission, Worker and Workbench checks passed; no inference, production service operation, production approval/reservation, manuscript operation, commit or push occurred.

R1 remains open. Three separate evaluator authorizations/reservations and lifecycle calls are not connected; production authorization/reservation provisioning remains outstanding; no single combined live-owner fixture covers Worker HTTP plus actual Writer/Workbench stores; independent final review remains pending. The four-call proposal is not an operational authorization, and route/quota/cost estimates remain unverified. Keep the $5 ceiling and every document-44 restriction in force.

## Latest context-reconciliation update

- Confirmed Git revisions: Mission `9070595` (copy-full-repair follow-up), Writer `47f6f647d` (origin-contract fix), Check `306a42b` (bounded config interface), Worker `b588d80`, Workbench `9fe6386`, Harness book `25f0a4e`.
- Confirmed production Mission on port 8790 and all five core services healthy. Port 8791 has no listener. No lifecycle action was required or performed.
- Confirmed the Writer registry modification is the Harness entry from HARNESS-02A. Writer's stored report still returns `stale: false` for its registered 30-chapter corpus; new `edition-2/` materials are not in that registered audit scope.
- Preserved Mission/Writer/Workbench/book dirty state. No source implementation was changed during context reconciliation.
- Recovered and checksum-verified documents 25–27. Owner then approved R1 engineering and confirmed the book purpose as separate decisions. Recovery provenance and the historical missing-context event are recorded in document 31; implementation is now authorized within R1.
- Owner-supplied REIN-UI-03 evidence is recorded as a bounded programme input in document 34: 43/43 observed does not mean deeply assessed or independently verified; lack of observed consumer edges does not mean unused. AR-06 is recorded as an incomplete conversational workflow case; root cause remains a hypothesis.
- HARNESS-02A-R1 code and deterministic checks are in progress. Confirmed purpose projection, registered-source preflight, exact project identity resolution, typed private Worker request preparation/response validation, structured pre-dispatch failure handling and UI submission outcome classification have been added. Worker inference, passage disclosure, production restart and manuscript edits remain prohibited by the current authorization boundary.
- Focused short checks in this pass: `backend/tests/test_harness_book_purpose.py` 10 passed (0.24s); `frontend/src/test/submissionOutcome.test.ts` 2 passed (0.78s); Python `compileall` succeeded. The browser-level `HarnessPage.test.tsx` is annotated long and intentionally not rerun. No full suites were run.
- Read-only Mission book/project registry values confirm registered root `C:\books\harness`; the fixed-source verifier matched all three shortlist SHA-256 values. The new API route remains source-only and was not deployed.
- Read-only Worker catalogue/preflight recheck on 2026-12-04 reports both intended routes `PROCEED_WITH_UNKNOWN_STATE` with quota unobserved. The catalogue still shows `attempts_per_route: 1`; no discovery or inference was performed. The typed generator payload now caps output at 1,200 tokens for three alternatives and rationales.
- R1 remains **IN PROGRESS**. Typed chapter-context execution, mocked end-to-end candidate retention/handoff and failure-recovery coverage, plus independent review, are still outstanding. Workbench author pairing is disabled and remains a reported operational blocker; it was not enabled or bypassed.

## HARNESS-02A-R1 — Writer handoff contract slice

- Read-only Writer source review confirmed its existing `/api/editorial-candidate-validations` POST/GET API and immutable durable receipt store; no competing Mission ledger is needed.
- Added a deterministic Mission adapter for one validated Worker alternative to Writer's exact-source request contract. The adapter uses the Writer-relative registered chapter path, normalizes source text as Writer does, and carries Worker/report/finding provenance.
- Read-only Workbench source review confirmed Chapter Improve is a distinct paired-author workflow. Its current configuration remains disabled because owner pairing is unavailable. No Workbench boundary was modified.
- Added a server-owned Work Envelope verifier that checks active status, exact scope and commission digest; dispatch remains false and the helper is not yet connected to an orchestration route.
- Focused Mission suite now passes 12 tests (0.23s). No Worker request, Writer HTTP write, production restart, manuscript change, commit or push occurred.
- Current observed repository snapshot: Mission `main` `9c06a62` with 11 dirty entries before this documentation update; Writer `main` `4347ff10c` clean; Workbench `main` `d56221b` clean; Worker `main` `b588d80` clean; Harness book `main` `25f0a4e` with 53 pre-existing untracked entries. Preserve all state; these are observations, not authorship claims.
- R1 remains **IN PROGRESS**. The Writer adapter and envelope verifier are contract-tested, but no end-to-end orchestrator, live Writer persistence/retrieval, Workbench candidate presentation, learning retrieval, full mocked failure matrix or independent review is complete.

## Completed in HARNESS-00

- Read-only source/research audit and 00–16 planning package created.
- Existing HARNESS-EVOLUTION-01/H0-H6, Mission workflows and application ownership recorded.
- No source, schema, config, manuscript, service, inference, test, commit or push action.

## Completed in HARNESS-01

- Reconciled the original proposed HARNESS-01 with the expanded owner commission.
- Qualified a five-layer logical architecture; distinguished agent execution, capability execution and ecosystem coordination.
- Audited prior H0–H6 evidence and updated repository revisions after external commits.
- Defined candidate project-understanding and team-participation contracts with three representative profiles.
- Compared three workflows and selected book-chapter cultivation as preferred, with exact chapter/finding deferred to the baseline preflight.
- Established current baseline facts and explicit missing measures; no measurements invented.
- Designed Mission interaction and recorded book learning outside manuscript.
- Prepared a focused HARNESS-02 implementation commission and review package archive.

## Completed in HARNESS-02A

- Added a read-only Mission profile projection for Mission, Worker and the Harness book. Confirmed software charters apply only to application profiles; book purpose remains unknown without a book-specific owner contract. Descriptive metadata, observed repository state and unknowns remain distinct.
- Made the book profile's candidate-only rule operational: Mission rejects generic Worker launches for the Harness book until the separate HARNESS-02B gate. No canonical manuscript mutation is permitted.
- Added a Mission Harness page section displaying project provenance, current repository observations and the book-cultivation gate.
- Registered `harness` in Writer with training disabled and its numbered chapter directory as the sole audit source.
- Generated and retained deterministic Writer baseline `edit-20261204T005824203220Z-2fddb251c810`, covering 30 chapter files at clean source revision `b27b6a59ea1d69f676c2a54a5ec69a6f93a50ebd`; the report records 65 review findings and explicitly makes zero model calls.
- Inspected Worker health, catalogue, route policy/pricing and model availability using GET operations only. No inference or cost reservation was made.
- Added focused deterministic API/UI tests. No production service was restarted and no canonical manuscript file was changed.

## Not done / deliberately deferred

- Independent architectural review is pending; no reviewer was available in this task.
- No chapter or Writer finding has been selected with the author; readability flags are review signals, not quality verdicts.
- Worker route availability is unknown despite recent cached availability; catalogue verification is unverified. No model route has been quality-qualified for chapter cultivation. The current H6 adapter accepts only free/local-only routes and carries no chapter passage/candidate workspace, so it cannot perform the commissioned task.
- No investigation reservation was made. The $5 ceiling remains; a bounded estimate and reservation must be attached to a selected scope before inference.
- No isolated candidate workspace, Worker chapter-context execution, independent review, failure/recovery trace, retained-learning retrieval demonstration or operational workflow has run.
- Mission changes are source-only and not loaded in the healthy live service. No deployment/restart, canonical manuscript change, commit or push occurred.
- HARNESS-02B requires a separate explicit operational approval.

## Readiness verdicts

| Area | Verdict | Reason |
|---|---|---|
| Existing capability reuse | CONDITIONAL GO | Strong existing owners and integrations; exact current route/continuity still needs validation. |
| Architecture boundaries | CONDITIONAL GO | Five logical layers preserve ownership; Worker chapter-context execution needs qualification. |
| Project understanding contract | CONDITIONAL GO | Read-only three-project projection and candidate-only book gate implemented with deterministic tests; durable cross-workflow learning remains unqualified. |
| Team participation contract | CONDITIONAL GO | Minimum task/participant contract defined; real flow must prove access remains scoped. |
| First vertical slice | CONDITIONAL GO | Book cultivation preferred; exact chapter and finding not selected. |
| Mission Control integration | CONDITIONAL GO | Existing Harness/Living Book/Writer surfaces reusable; one interaction adjustment likely needed. |
| Evaluation baseline | CONDITIONAL GO | Deterministic Writer report frozen at a clean source revision; no human editorial selection or operational measures yet. |
| Book integration | CONDITIONAL GO | Learning record complete; chapters remain drafts and no manuscript edit was made. |
| HARNESS-02A-R1 readiness | IN PROGRESS | Governing sources recovered; R1 and purpose separately approved. Deterministic implementation and candidate shortlist are in progress. |
| HARNESS-02B readiness | HOLD | Baseline exists; route availability/quality, candidate isolation, independent review, selected finding, bounded cost reservation and explicit approval remain. |

## Repository status

HARNESS-01 start and end were collected using the same full untracked-file setting: git status --porcelain --untracked-files=all, plus HEAD and branch. At start Mission was 56a94e6/main with 150 dirty entries. At end Mission remains at the same HEAD/branch with 159 dirty entries. Seven new package files account for seven entries; two additional entries are outside this package in the already-dirty Mission tree and were not touched by this work. I did not stage, clean, or overwrite them.

At HARNESS-01 start Writer was bd6b6f0f1/main, clean. After the documentation and archive work, three modified Writer files were observed: packages/writer-runtime/writer_runtime/domains/validation/editorial_candidate.py, tests/runtime/test_improve_handoff.py and tests/runtime/test_origin_contract.py. This work performed read-only inspection in Writer and wrote no files there; their origin is unknown, and they were left untouched. All other inspected repositories match their HARNESS-01 start HEADs and dirty counts in 17-HARNESS-01-QUALIFICATION.md. No source repository was intentionally modified.

Nothing was staged or committed. See SOURCE-REGISTRY.md for the earlier HARNESS-00 snapshot and current stage snapshot.

## Recommended next action

Complete R1 implementation, focused deterministic qualification, three-candidate shortlist, and independent source review if a reviewer is available. Prepare the operational approval package and stop before inference or HARNESS-02B.

## HARNESS-02A-R1 — Lifecycle qualification implementation

- Added a single-attempt, dependency-injected coordinator that requires an independently verified HARNESS-02B authorization in addition to the active scoped Work Envelope. The verifier must also prove a persisted investigation reservation and estimate within the hard $5 ceiling. The production boundary remains closed until that separate authorization and reservation exist.
- The coordinator joins the fixed purpose/source/finding binding, active objective and exact envelope digest, Worker request/response validation, Writer-owned immutable validation receipts, and Workbench's durable pending-only proposals. It returns receipt/proposal references and explicitly leaves semantic quality unverified and author approval pending.
- Added an additive Workbench `mission_cultivation` provenance mode. It binds the current raw chapter digest, Mission envelope/finding, Writer receipt and Worker generation record; it rejects fabricated ALIVE and independent critique provenance. The existing ALIVE path is preserved.
- Added deterministic synthetic-port tests for complete three-candidate flow, absent/separation-invalid authorization, ambiguous Worker failure without retry, partial Writer retention, and Workbench outage after Writer retention. The flow now retrieves each Writer receipt, requires current source freshness and PASS source/span/candidate-delta gates, and returns bounded learning-record reference/digest. No model or application endpoint is called by these Mission tests.
- Writer's existing focused candidate-validation test was run with the verified no-install PowerShell command now recorded in its development testing guide: 5 passed in 1.41s. No dependency or global config was changed.
- Focused Mission tests: `test_harness_cultivation_lifecycle.py` plus `test_harness_book_purpose.py`, 20 passed in 0.59s. Three directly targeted Workbench admission cases passed in 4.36s process time, including the long-marked new-provenance case and regression checks for the legacy ALIVE and loopback service paths. Writer's focused test `test_editorial_candidate_validation.py` passed 5/5 in 1.41s using the documented no-install command. No other long or broader suites ran. Mission reports two environment warnings (AnyIO's deprecated `CallSpec2` alias and unsupported pytest `timeout` config); they did not affect results. No production service was restarted; no actual Worker dispatch, Writer API write, or Workbench proposal admission occurred. The deterministic mock lifecycle is implementation qualification only, not a live operational demonstration.
- Independent source review remains pending. HARNESS-02A-R1 is still **IN PROGRESS** until the focused suites and independent review are complete. No inference, manuscript disclosure/edit, production restart, or git commit/push command was issued by this work. Mission HEAD was observed advancing from `9c06a62` through `85ad9cf` to `5a01cb3` (`origin/main` matched `5a01cb3`) during the task; the source of those concurrent revisions is unknown. Additional current changes remain uncommitted.

## HARNESS-02A-R1 supplementary lifecycle review — 2026-12-04

The owner-supplied lifecycle review and production-boundary commission are preserved verbatim in [37](37-HARNESS-02A-R1-PRODUCTION-BOUNDARY-COMMISSION.md). The implementation disposition is [38](38-HARNESS-02A-R1-LIFECYCLE-REVIEW-DISPOSITION.md). Mission's focused synthetic suites passed 25/25 in 0.74s; the targeted Workbench Mission-provenance test passed 1/1; Worker parsed the pinned private single-route policy. The report details partial fixes and open findings.

R1 remains open. There is still no authoritative production HARNESS-02B authorization/reservation provider, Worker output recovery after restart, full actual Mission→Writer→Workbench fixture, independent editorial evaluation integration, or new workflow-outcome learning persistence. The independent source review is recorded in document 38. No live inference, passage disclosure, production write/restart, manuscript edit, commit or push occurred.

## HARNESS-02A-R1 integration continuation — 2026-12-04

Document [45](45-HARNESS-02A-R1-INTEGRATION-CONTINUATION-IMPLEMENTATION.md) records the current continuation. Worker result recovery is opt-in, bounded and disabled by default; Mission now has a loopback-IP-only GET adapter that binds request, operation, authorization and reservation identity. The combined fixture invokes that adapter through a synthetic HTTP transport and continues through actual temporary Writer and Workbench APIs/stores. Latest focused retest passed Mission adapter/lifecycle/Work Outcome 28/28 and cross-application fixture 4/4. The combined fixture has not yet connected to an actual Worker HTTP server; its route is tested separately. Three evaluator dispatches with separate authorization/reservations, the production authorization/reservation provisioning interface, an actual-Worker combined fixture and focused final independent review remain open. No live inference, production action, manuscript write, service restart, commit or push occurred; HARNESS-02B remains unauthorized.

Follow-on implementation after document 38's initial review: Mission now creates an atomic submission claim through existing Work Outcome `WoExecutionLink`, checks and consumes a pre-provisioned per-investigation reservation in the existing `Setting` store, and settles successful Worker cost evidence while keeping billed cost unknown unless observed. Independent follow-up confirms the cost-evidence digest check; reservation issuance and ambiguous outcome recovery remain open. Lifecycle learning retrieval now passes the current objective ID, and objective misses do not fall back to unrelated records; workflow outcome persistence is still open. A Luna evaluator request contract derives prior identity from the successful, request-matched Worker result and binds the candidate output; synthetic assessment validation is tested, but lifecycle evaluation integration is still open. Focused Mission tests pass 34/34 in 2.61s. Document 42 now qualifies the real isolated cross-application fixture; Worker result recovery remains open.

## HARNESS-02A-R1 — Priority 1 integration qualification

Document [42](42-HARNESS-02A-R1-INTEGRATION-QUALIFICATION.md) records actual Mission→Writer→Workbench owner-path compatibility in temporary repositories and stores. The fixture covers LF/CRLF, Unicode, final newline and ambiguous paragraph mapping; Writer's receipt is retrieved and verified, Workbench's pending proposal is recovered through a fresh app instance, and the source remains byte-identical. Worker output and Writer's deterministic validation result are synthetic. Document [43](43-HARNESS-02A-R1-WORKER-RESULT-RECOVERY.md) records Worker’s in-memory response cache and digest-only optional execution ledger. Mission now persists an `outcome_unresolved` terminal state for ambiguous dispatch/response failures, retains the reservation conservatively and blocks duplicate dispatch. The combined focused fixture/lifecycle/envelope/admission run passed 37/37 in 22.19s. Successful Worker result recovery remains open; R1 continues with evaluator lifecycle integration, isolated authorization/reservation provisioning, outcome-learning persistence and final independent review.

## HARNESS-02A-R1 final engineering closure — 2026-12-04

The owner accepted document 45 within its bounded scope and authorized the final R1 engineering closure in document [46](46-HARNESS-02A-R1-FINAL-ENGINEERING-CLOSURE-COMMISSION.md), SHA-256 `E50A09527288D489EACEDA1AB9BD96467E3E298A0B7F2D6127612CD678B93F9A`. This supplements documents 37, 41 and 44. Remaining work: evaluator execution/recovery, synthetic exact-scope authorization with separate reservations, workflow-owned evidence-linked outcomes, combined actual Worker HTTP plus Writer/Workbench isolated fixture, resource-plan reconciliation including separately counted route qualification, minimal fail-closed Mission operator interaction and final independent review. No live inference or production approval/reservation is authorized. HARNESS-02B remains NOT APPROVED and HARNESS-03 is out of scope.

## HARNESS-02A-R1 final engineering report — current disposition

Document [47](47-HARNESS-02A-R1-FINAL-ENGINEERING-CLOSURE-REPORT.md) consolidates the implemented evaluator lifecycle and recovery, isolated synthetic provisioning/revocation, actual Mission persistence, automatic evidence-linked outcome record, actual Worker HTTP recovery fixture, Writer/Workbench durable handoff and fail-closed operator view. Independent review closed the server-side owner provisioning route criterion and found Mission evidence and route-binding issues. Mission now requires the expected route/policy, binds them into the claim digest, rejects reservation and retry mismatches, and persists the bound route; the integrated fixture asserts one generator and three evaluator records. Work Envelope/API + integrated lifecycle tests pass 3/3; Harness UI passes 13/13. The opt-in PostgreSQL concurrency test passed 1/1 against a disposable PostgreSQL 17 `mc_test` container and covered competing submissions, concurrent reservations and settlements to exactly `$5`. The container was removed; Docker Desktop returned to stopped state. Independent reviewer final disposition is pending. No live route probes were made. **R1 remains IN PROGRESS pending final independent disposition; HARNESS-02B remains NOT APPROVED.**
