# HARNESS-02A-R1 — Final engineering closure report

**Date:** 2026-12-04  
**Commission:** [46 — Final engineering closure](46-HARNESS-02A-R1-FINAL-ENGINEERING-CLOSURE-COMMISSION.md)  
**Disposition:** Bounded R1 engineering work is implemented and synthetically qualified. **R1 is not closed or independently accepted.**  
**Operational authority:** HARNESS-02B remains **NOT APPROVED**. This report authorizes no model call, passage disclosure, production approval/reservation, service operation, deployment, manuscript change, commit or push.

## Verdict

The remaining R1 lifecycle is now demonstrated in one isolated four-application fixture. Mission's real coordinator and temporary Work Outcome database provision four separate reservations from a synthetic owner-approved proposal, claim and settle each invocation, and automatically persist an evidence-linked outcome. A real Worker HTTP process executes a deterministic synthetic provider, retains each successful result, loses process state, restarts against the same temporary retention directory, and returns each result through its keyed recovery route. Actual temporary Writer and Workbench APIs persist three receipts and three pending proposals with candidate-bound independent assessment provenance.

This is implementation evidence, not an editorial result. The content, model provider, owner approval, reservation store, and Writer's validation engine are synthetic or substituted as listed below. No book passage or registered chapter corpus was used. Independent review found an unexposed owner provisioning route, route-attribution/binding issues, and missing concurrent-consumption evidence. The route and binding issues are now implemented, tested and statically re-reviewed. Concurrent consumption remains unqualified because the opt-in PostgreSQL test has not run, so R1 cannot yet close.

## Consolidated lifecycle trace

| Step | Evidence | Disposition |
|---|---|---|
| Synthetic owner approval and exact-scope reservation provisioning | Temporary Mission SQLite database; one synthetic human approval event; one generator plus three evaluator reservations; $2.00 total reserved under a $5.00 ceiling | Passed in isolation; no production approval or reservation |
| Generation dispatch and response loss | Actual `POST /v1/work` to Worker with the exact generator route/policy; deterministic in-process provider emits three synthetic alternatives; fixture terminates the Worker process after its successful response | Passed; no real inference |
| Generation result recovery | Worker restarts on the same temporary retention directory; Mission recovers by request, operation, authorization and reservation identity; no second generation dispatch | Passed |
| Writer validation and receipts | Actual Writer API, validation request contract and temporary SQLite receipt store; deterministic validation engine returns fixed PASS evidence | Three receipts persisted and retrieved; validator substitution remains explicit |
| Independent candidate evaluation | Three separate actual Worker HTTP requests use GPT-6 Luna route configuration and digest-bound synthetic assessments; each response is lost, Worker restarts and the retained result is recovered | Three separate reservations, claims and settlements; verified family `gpt` differs from generator family `deepseek` |
| Workbench handoff | Actual Workbench API, chapter parser and temporary file-backed proposal store | Three proposals persist as `pending`; exact candidate/assessment digest and execution provenance retained; no approval or apply |
| Mission settlement and outcome | Actual temporary Mission `WoExecutionLink`/`Setting` persistence | Four execution links settle; provider billing remains unknown; lifecycle writes and retrieves a synthetic project/objective-scoped outcome; unrelated objective returns no record |
| Source integrity | Synthetic temporary chapter contains LF/CRLF, Unicode and repeated-paragraph cases | Existing integration assertions preserve source bytes and reject ambiguous mapping; canonical corpus untouched |

The integrated success path observed four unique Worker request IDs: one generation and three evaluations. All four results were recovered after a Worker process restart. No invocation was redispatched during recovery. Mission's durable execution rows now preserve the claimed reservation's route: one `default_deepseek_go` and three `default_luna_go`, verified by the integrated fixture. The lifecycle also preserves the `unavailable` and `rejected` evaluator states in the Workbench request and keeps author decision `pending`.

## Actual and synthetic components

| Component | Used in the fixture | Boundary |
|---|---|---|
| Mission | Actual cultivation coordinator; actual Work Outcome `EnvelopeService`; actual SQLAlchemy models and migrations on temporary SQLite | Proposal approval and reservation inputs are synthetic records; production database and routes were not used |
| Worker | Actual Bun Worker HTTP server, model executor, request validation, bounded result retention and keyed GET recovery | `ModelProvider` is deterministic and local to the fixture; it makes no network call and invokes no model |
| Writer | Actual candidate API, source/span binding, validation request contract and temporary immutable receipt store | Validation engine is a fixed deterministic PASS substitute; semantic editorial validation was not run |
| Workbench | Actual app/API, chapter parser, proposal validation and temporary durable proposal store | Synthetic book/chapter only; proposals remain pending and were not applied |
| Content and decisions | Synthetic passages, fake owner approval event, temporary reservation plan | Not owner approval for HARNESS-02B; not editorial experience or book evidence |

## Authorization, reservation and outcome details

- The bounded server-side provisioning method accepts exactly one generator route and three evaluator routes, rejects invalid/expired estimates and commitments beyond $5, and requires a current approved candidate-only HARNESS proposal, a human approval event, a matching active envelope, objective and finding link. A narrow `POST /api/harness/cultivation/reservations` endpoint now exposes this operation; it cannot create approval or dispatch work. Its isolated HTTP test verifies provision/duplicate behavior, rejects caller-supplied approval flags, and refuses an unknown approval identity. The end-to-end fixture uses the same service against its isolated database; no production endpoint was called.
- The fixture reserved `$0.50` for each of four editorial operations (`$2.00` total). Unique reservation IDs and submission IDs were used. A changed plan conflicts; duplicate provisioning is idempotent. Owner revocation is limited to an unclaimed reservation. An expired plan and over-ceiling request are refused.
- Existing `WoExecutionLink` claims and HARNESS budget `Setting` records remain the execution ledger. Each invocation has a separate durable claim, result evidence digest and cost/usage settlement. Unknown provider billing remains `unknown`.
- The lifecycle-generated outcome records project and confirmed-purpose revision, objective and execution identity, candidate digests, Writer receipt IDs, assessment references and verdict state, Workbench proposal IDs, resource settlement, result-recovery evidence, and `author_decision: pending`. It contains no manuscript passage. The exact-objective retrieval is integrity-checked and bounded to 20 records/64 KiB per artifact; an unrelated objective does not retrieve the record.
- The outcome classification is `synthetic_pending_author_review`. It must not be reclassified as an actual editorial outcome.

## Operator interaction

Mission's Harness page now has a **Cultivation** view with project/purpose, candidate selection, the exact educational objective/finding after preflight, the four-call editorial plan, separate two-call route-admission proposal, dated resource estimate, progress and handoff status. Its only action is the existing read-only registered-source preflight. It has no approve, reserve, dispatch or apply control. The view explicitly states HARNESS-02B is not authorized and distinguishes synthetic records from live results.

## Resource and invocation reconciliation

The proposed operational plan has six calls before any correction:

| Purpose | Calls | Dated allowance-equivalent estimate |
|---|---:|---:|
| Live Worker route-admission probe with synthetic, passage-free input: DeepSeek V4.1 Flash | 1 | `$0.0001536` |
| Live Worker route-admission probe with synthetic, passage-free input: GPT-6 Luna | 1 | `$0.0007200` conservative per-evaluation cap |
| Generate three alternatives: DeepSeek V4.1 Flash | 1 | `$0.0009000` |
| Evaluate three alternatives: GPT-6 Luna | 3 | `$0.0021600` |
| **Total before correction** | **6** | **`$0.0039336`** |

The two route-admission probes would be live Worker/provider calls with synthetic, passage-free inputs; they remain proposed and unrun. Their combined dated allowance-equivalent estimate is `$0.0008736`. The four editorial calls remain under the proposed `$2.00` application-side reservation. If the two probes are separately approved, the previously proposed `$0.50` per probe yields `$3.00` total application-side commitment, still within the `$5.00` hard ceiling. These rates are historical 2026-11-08 catalogue estimates, not current prices, invoices, quota or a provider-enforced cap. Route availability remains unknown. A correction call is excluded and requires a new bounded decision. No live route qualification or model call occurred during R1.

## Verification

- Mission focused suites: **40 passed** in 11.56s across cross-application integration, cultivation lifecycle, result adapter, book-purpose contract and the targeted Work Outcome reservation/outcome cases. The new missing/rejected evaluator cases passed separately: **2 passed**. A final integration/provisioning rerun passed **2/2**.
- Worker: `bun test tests/harness-result-retention.test.ts tests/request.test.ts` — **19 passed**; `bun run typecheck:worker` — passed.
- Workbench: `tests/test_review_studio_candidate_admission.py` — **13 passed** in 15.06s.
- Mission frontend: `bun run test src/test/HarnessPage.test.tsx` — **13 passed**.
- Reservation provisioning API: isolated Work Envelope test exercises HTTP provision, HTTP duplicate, malformed extra-field refusal and unknown-proposal refusal — **1 passed**. Independent review closed the server-side provisioning-route criterion; the UI remains read-only and does not trigger provisioning.
- After independent review identified a route-mismatch possibility, the claim now receives and checks the coordinator's expected model route and policy against the selected reservation before consuming it. The focused Work Envelope test verifies a generator cannot claim the evaluator reservation; the combined lifecycle fixture verifies persisted route counts.
- Final Mission rerun: Work Envelope claim/mismatch/retry test, reservation API test and actual Worker HTTP→Writer/Workbench integration test — **3 passed**; opt-in PostgreSQL concurrency test — **1 skipped** because `MC_TEST_DSN` is absent (7.81s; executed with the Workbench virtual environment and explicit sibling package paths). The independent reviewer completed final static review of these route guards and test logic; PostgreSQL execution remains the sole open engineering qualification gate.
- PostgreSQL reservation race: the opt-in `@pytest.mark.long` test in `backend/tests/test_postgres_integration.py` ran against a disposable PostgreSQL 17 container created for this test only, bound to loopback with database name exactly `mc_test`. It races distinct submissions against the same reservation, claims other reservations concurrently, and settles four `$1.25` reservations concurrently to exercise the exact `$5` ceiling. It asserts one permitted same-reservation claim, route identity totals of one DeepSeek/three Luna, four durable settlements and unknown provider billing. **Passed 1/1 in 0.95s.** The fixture verified actual database identity before resetting its schema. The `--rm` container was stopped after the test; Docker Desktop returned to its prior stopped state. No production database was contacted.
- Python warnings: Starlette's `httpx` TestClient deprecation and the Workbench environment's unsupported pytest `timeout` option. They did not affect results. No full backend/frontend suite or unrelated long suite ran.

## Independent review and remaining disposition

The independent reviewer inspected the complete R1 scope. They found and closed the owner-provisioning route gap, then found route-attribution defects: initially evaluator execution rows were stored as the generator route; then the claim did not compare the coordinator's requested route to the reservation; finally the policy argument and duplicate retry were not fully bound. Mission now validates the expected route/policy pair against the exact reservation, includes both in the claim digest, checks duplicate execution route, and persists the reservation route. Focused tests cover mismatched policy/route retries, and the integrated fixture asserts one generator and three evaluators. The strict `POST /api/harness/cultivation/reservations` route is independently accepted at server/API scope; its isolated HTTP test passes. Final independent static review found the route guards and opt-in PostgreSQL test logic coherent. The opt-in PostgreSQL test has now passed against a disposable isolated `mc_test` database. Final independent disposition after this execution is pending. Focused tests and source review do not substitute for acceptance. Commission 46 prohibits manufacturing acceptance. Therefore:

- The integrated lifecycle, recovery, bounded server provisioning, route-identity evidence and fail-closed operator view are implemented at the demonstrated synthetic scope. The commissioned PostgreSQL concurrency criterion remains open.
- **HARNESS-02A-R1 remains open pending the independent reviewer's final disposition of the PostgreSQL execution evidence.** The isolated concurrency gate passed; current focused evidence is not a full-suite or production qualification.
- HARNESS-02B remains an owner decision. Before it can be considered, complete independent review, refresh both Worker route preflights and dated estimates, decide on the six-call plan and reservation, select and confirm the exact candidate/source, and confirm the normal Workbench pairing/author-review path. No operational action is implied by these prerequisites.
- No changes were deployed or restarted. No production authorization/reservation, inference, passage disclosure, manuscript write, commit or push occurred.

## Source changes

Mission coordinator, reservation/outcome persistence, the server-owned reservation endpoint and focused API/integration/lifecycle/Work Outcome tests, Mission Harness UI/test, Worker actual HTTP fixture and Workbench assessment provenance changes are present in their existing worktrees. They remain uncommitted. Existing unrelated dirty state and the original registered 30-chapter corpus were preserved.
