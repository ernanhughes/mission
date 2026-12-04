# 16 — Programme status

**Current stage:** HARNESS-02A-R1 implementation · **Date:** 2026-12-04
**State:** Owner approved the recovered 17-section R1 commission and confirmed the proposed book-purpose contract on 2026-12-04. Engineering is authorized within R1. Model inference, manuscript disclosure, production restart, canonical manuscript modification and HARNESS-02B remain separately gated. See `CURRENT-HANDOFF.md` and recovery event 31.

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
- Focused Mission tests: `test_harness_cultivation_lifecycle.py` plus `test_harness_book_purpose.py`, 19 passed in 0.27s. The Workbench new-provenance case is marked long with its existing candidate-admission module; this directly targeted case passed in 0.16s (1.69s process time) and was run because the changed boundary is its direct subject. Writer's focused test `test_editorial_candidate_validation.py` passed 5/5 in 1.41s using the documented no-install command. No other long or broader suites ran. Mission reports two environment warnings (AnyIO's deprecated `CallSpec2` alias and unsupported pytest `timeout` config); they did not affect results. No production service was restarted; no actual Worker dispatch, Writer API write, or Workbench proposal admission occurred. The deterministic mock lifecycle is implementation qualification only, not a live operational demonstration.
- Independent source review remains pending. HARNESS-02A-R1 is still **IN PROGRESS** until the focused suites and independent review are complete. No inference, manuscript disclosure/edit, commit or push occurred.
