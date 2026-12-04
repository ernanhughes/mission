# AR-06 - Acceptance assessment

## AR-06-FINAL - execution and acceptance (2026-12-03/04)

**Status: executed; browser/operational acceptance PASS; Stephanie conversational gate NOT MET; full AR-06-FINAL acceptance is not claimed.** The editorial contract now carries the explicit rubric and `no_change`; a full browser-driven Review Studio run and live Stephanie conversations were executed against the isolated Distillation chapter. Four pending proposals are left untouched: the original `rs-20992e3440e34a85`, the browser run's `rs-479d25b7241c4522`, the failed-turn duplicate `rs-e49a8f18f427485c`, and the clean-retry Stephanie proposal `rs-f8329623562c44bb`. Nothing was approved, applied, undone, withdrawn, rejected, committed, or written to the manuscript. Editorial usefulness is reported separately from operational success: A and B were judged `revise`, not accepted, and only C returned `no_change`.

Full command/request/cost report: `docs/acceptance/AR-06-FINAL/REPORT.md`. Machine-readable evidence: `docs/acceptance/AR-06-FINAL/AR-06-FINAL-EVIDENCE.json`, `browser-acceptance.json`, `stephanie-acceptance.json`, `cases.json`, `case-c-generation.json`, `case-c-critique.json`, `natural-language-rerun.json`, `natural-language-editorial-attempt.json`, `natural-language-editorial-attempt-34.json`, `natural-language-editorial-attempt-35.json`.

| Gate | Status | Evidence |
|---|---|---|
| Extended critique contract (clarity, technical accuracy, meaning, reader comprehension, authorial voice, formatting, genuinely preferable, `no_change`) | IMPLEMENTED - TEST VERIFIED - LIVE VERIFIED | `backend/mission_control/editorial_ai.py`; 32 focused backend tests passed; live critiques returned the rubric for A, B and C; `accept`/`no_change` cross-field rules tested |
| Browser-driven Review Studio acceptance | PASS | Actual Mission Control UI at 1600px: Case A selected at ALIVE body 2277-2654, generation reviewed, alternative 2 critiqued, pending proposal `rs-479d25b7241c4522` retained; screenshots 01-05; no approval/apply |
| Stephanie conversational acceptance | **NOT MET** | Live chats #30-#35. Earlier turns required operator-shaped prompts and a second conversation; messages 90 and 95 failed `tool_call_id_invalid`, with message 90 executing a critique and message 95 creating duplicate `rs-e49a...`. #32 retrieval-only succeeded; #33 repeated read after search; #34 avoided read but reused a call id; #35 avoided read, completed one generation, then exhausted the tool/continuation budget on extra searches before critique or recommendation. The gate remains open |
| Source integrity | PASS | Complete source SHA-256 `0652cd1f...`; capture `5b1eb8aa-9645-4de3-86a9-38eadacdcaaa`; manuscript hash unchanged after all runs; all four proposals bound to the same source |
| Workflow execution | PASS | One generation and one successful critique per editorial case; Worker routes `default_deepseek_go` / `default_luna_go` observed as `deepseek-v4.1-flash` / `gpt-6-luna`; no fallback or retry inside a successful case |
| Pending retention | PASS | `rs-20992e3440e34a85`, `rs-479d25b7241c4522`, `rs-e49a8f18f427485c`, `rs-f8329623562c44bb` all `pending`; approval false; `applied: {}`; Writer validation null. `rs-e49a...` is an acknowledged duplicate created by failed message 95 and is not withdrawn or rejected |
| Restart recovery | PASS for the existing result; new proposals not separately restart-tested | Mission restart at 19:08 recovered `rs-20992e3440e34a85` as pending with the same source and ledger; the environment also restarted all services mid-task and the existing proposal/ledger survived. The three created records (browser, failed-turn duplicate, clean Stephanie retention) were not put through another restart |
| Editorial usefulness | PASS WITH LIMITATIONS | A `revise` (genuinely_preferable false), B `revise` (genuinely_preferable false; meaning/protected flags false), C `no_change` (all rubric scores 5). A and B were retained only as pending proposals because the operator explicitly requested retention; their critiques did not endorse them |
| Budget compliance | PASS | Mission ledger cap $5.00, estimated $0.0325311, reserved $0.00. AR-06-FINAL added $0.0188431, including $0.0071300 of retries/exploration. Stephanie's separate chat ledger added $0.02837750 high (including all natural-language attempts); page total $0.193643 of $5.00 |
| Existing pending proposal preserved | PASS | `rs-20992e3440e34a85` remains `pending`, source `0652cd1f...`, replacement `755c8e58...`, approval false, `applied: {}` |
| No automatic modification | PASS | Manuscript SHA-256 `0652cd1f1fbf3eda0108b4720c96c43e5b5699a179bfeaa42c29c7e98eb0f539` before and after; no approval/apply/undo call; no commit or push |
| Focused tests | PASS (one pre-existing unrelated failure recorded) | Mission 32 passed after the validator fixes; Stephanie `test_mission_books_tools.py` 14 passed; read-only reuse, side-effect reuse, duplicate-ID, and manifest tests passed; full `test_worker_chat.py` 27 passed, 1 pre-existing failure on a stale tool-result-excerpt assertion. Frontend build was not run during the correction pass because REIN was using it |
| Failed-tool-call side effect | FIXED - TEST VERIFIED | All tool-call IDs in one model list are prevalidated before any tool executes; duplicate valid-retention + invalid-ID test asserts the registry was never called |

Remaining limitations are recorded in the report: the first Stephanie retrieval turn repeated reads; messages 90 and 95 both failed on `tool_call_id_invalid`; message 90 executed a critique and message 95 executed the duplicate retention before failing; #33 repeated read, #34 reused a call id, and #35 completed generation but exhausted the tool/continuation budget before critique; success required operator-shaped single-tool prompts and a second conversation; the Stephanie proposal-readback tool returns status/approval flags but not source/replacement hashes; the new proposals were not independently restart-tested; and A/B were not editorially endorsed even though they were retained pending at the operator's explicit request. The Stephanie conversational gate remains **NOT MET**.

---

## AR-06-CLOSE - prior canonical checklist (2026-12-03)

**Status: complete live editorial workflow verified; focused independent review returned PASS WITH CONDITIONS and the concrete conditions were addressed.** The live run used the isolated Distillation chapter, a real Worker generation, a separate Worker critique, and a pending-only Workbench proposal. Nothing was approved or applied. The browser walkthrough and a Stephanie-originated chat turn remain unrun, so this is not a claim of full AR-06 conversational acceptance.

Detailed evidence: `AR-06-CLOSE-EVIDENCE.md` and `AR-06-CLOSE-EVIDENCE.json`.

| Gate | Status | Evidence |
|---|---|---|
| Source identity resolution (project, chapter, capture, source hash, exact offsets) | IMPLEMENTED · TEST VERIFIED · LIVE VERIFIED | Live read: capture `5b1eb8aa-9645-4de3-86a9-38eadacdcaaa`, source `0652cd1f…`, ALIVE body span 899–1100 (canonical file 1462–1663), selected `2297f94f…`; ALIVE body hash `ba1ef58c…` checked |
| Stale-source rejection | TEST VERIFIED · LIVE VERIFIED | Unit source-binding tests; live wrong capture → HTTP 409 `source_capture_changed` |
| Exact passage validation | TEST VERIFIED · LIVE VERIFIED | Unit span/selection checks; live wrong text → HTTP 409 `selection_binding_failed` |
| Generation followed by critique | IMPLEMENTED · LIVE VERIFIED | `wrq_2787b5…` (DeepSeek V4.1 Flash) and `wrq_4c4346…` (GPT-6 Luna); actual wording and critique recorded; no deterministic end-to-end generate→critique test |
| Bounded model/tool calls | TEST VERIFIED · LIVE VERIFIED | One generation, one critique, no fallback or retry; deterministic transport-failure test holds the reservation |
| Budget reservation and settlement | TEST VERIFIED · LIVE VERIFIED | Persistent ledger: cap $5.00, estimate $0.013688, reserved $0.00; both calls `settled` |
| Failure handling | TEST VERIFIED | `test_worker_transport_failure_holds_reservation_for_reconciliation`; source failures exercised live |
| Restart recovery | LIVE VERIFIED (clean shell, persisted config) | First restart exposed a home override; launcher fixed and lifecycle now resolves persisted User/Machine home and book root. A restart with Workbench env variables removed recovered proposal `rs-20992e3440e34a85` as `pending`. |
| Pending-only proposal retention | IMPLEMENTED · LIVE VERIFIED (forwarding unit tested) | Proposal `rs-20992e3440e34a85`, conversation `20261203-180010-e14c`, status `pending`; approval false; Writer validation null. Mission forwarding is unit-tested; Workbench persistence is live-verified. |
| Idempotent retry | LIVE VERIFIED | Same idempotency key → `duplicate: true`, same proposal, `pending` |
| No automatic manuscript modification | TEST VERIFIED · LIVE VERIFIED | Manuscript SHA-256 unchanged `0652cd1f…`; isolated book git status clean; `applied: {}` |
| Stephanie-originated chat turn → editorial API | NOT RUN | The live workflow was exercised through Mission's editorial API, the same service boundary used by Stephanie; no authenticated Stephanie chat turn is claimed |
| Browser walkthrough / screenshots | LIVE VERIFIED (proposal readback) | Review Studio at `/review-studio?project=…&chapter=06-chapter.md&proposal_conversation_id=…&proposal_id=…` rendered the authoritative pending proposal, source hash, Worker IDs, original and replacement. Screenshot: `docs/acceptance/AR-06-CLOSE/review-studio-pending-proposal.jpeg`. A full browser-driven selection→generation→critique walkthrough was not run. |
| Independent review | PASS WITH CONDITIONS; conditions resolved | Review confirmed live binding, settled budget, pending state and unchanged manuscript. Span basis, ALIVE body digest, restart persistence and deterministic span assertions were corrected. Remaining: browser walkthrough and Stephanie-originated chat turn. |

The live proposal is deliberately left pending. It was not approved, applied, or written to the manuscript.

---

## Prior assessment (2026-12-02; superseded by the live evidence above)

**Verdict at that time: PARTIAL IMPLEMENTATION; not accepted as a conversational vertical slice.** Seven read-only tools were live, and the persistent chat executor contained a bounded Worker-backed tool loop. The service had restarted in the owner-directed no-password loopback mode. Latest transport changes compiled; their fixture rerun was deferred because the focused loop module was marked long. No authenticated live conversation or proposal admission had been demonstrated.

| Gate | Decision | Evidence |
|---|---|---|
| Registered-book read through Mission | Pass for API capability | Managed `/api/mission-tools` listed 34 books without paths; exact isolated project resolved. |
| Current chapter read | Pass for API capability | Current capture and source digest are rechecked around reads. Model-facing retrieval returns up to three matching excerpts capped at 4,000 characters with offsets and source identity. |
| User-directed chapter discussion | Not run | Worker route and persistent JSON-schema-validated tool loop are implemented in Stephanie. Managed restart is verified; live multi-turn use remains unverified. |
| Worker-backed suggestion and bounded budget | Partial | The loop is Worker-only, privately preflighted per call, and reserves/reconciles against a persistent `$5.00` cap. Deterministic budget exhaustion is tested. No user-directed suggestion was generated. Prior aggregate allowance-equivalent estimate is `$0.003922925–$0.006299350`; current investigation reservations total `$0.056299350` including one Luna timeout with unknown usage. Worker quota/invoice state remain unknown. |
| Durable Workbench proposal and idempotent retry | Not run | Managed Workbench home cannot see the earlier qualification conversation; no new admission was attempted. |
| No Stephanie approval/apply/undo capability | Pass for tool registry | Manifest exposes seven read tools; there are no approval/apply/undo tools. Mutation endpoints were not exercised from Stephanie. |
| No arbitrary filesystem access | Pass for tool inputs/outputs | Identifiers are registry-bound; paths are not accepted or returned by the tool API. Unit tests reject traversal and unregistered chapters. |
| Browser walkthrough | Not run | No screenshot |
| Stephanie deterministic loop tests | Partial | The earlier Worker chat adapter plus Mission tool/context command passed 21 tests in 2.81s, before changing paid-route execution from `structured.v1` to raw Worker transport with local schema validation. The updated loop assertions compile but were not rerun; `tests/test_worker_chat.py` is marked `long` and excluded from routine runs. |
| Local authentication | Owner-directed waiver | User asked to remove password/authentication. `.env` uses `SIS_AUTH_DISABLED=true`; app binds to `127.0.0.1`, insecure remote auth acknowledgement is false, and `/api/mission-tools` plus `/chats` return HTTP 200 without login. This waives the earlier authenticated-owner condition for local use. |

Do not call AR-06 accepted until the managed Worker chat has a live multi-turn conversation, user-directed suggestion, durable proposal readback/idempotency, and browser walkthrough with reproducible evidence. The owner has waived password auth only for the loopback local service. No long corpus suites were run.
