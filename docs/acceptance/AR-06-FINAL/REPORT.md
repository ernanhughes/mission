# AR-06-FINAL - execution and acceptance report

**Date:** 2026-12-03/04
**Scope:** `C:\Projects\mission` and `C:\Projects\stephanie`
**Result:** Executed. Browser/operational acceptance passed. **Stephanie conversational acceptance is NOT MET**: the live loop required operator-shaped prompts, failed twice on `tool_call_id_invalid`, #33 repeated retrieval before generation, #34 fixed read-tool visibility but failed on a reused call id, and #35 succeeded through generation but exhausted the tool/continuation budget before critique/recommendation. Four pending proposals remain, including the acknowledged failed-turn duplicate `rs-e49a8f18f427485c`. None was approved, applied, undone, withdrawn, rejected, committed, or written to the manuscript.

This report separates **operational success** from **editorial usefulness**. A workflow can complete, bind to the source, and retain a pending proposal while the independent critic still says `revise`. That is what happened in Cases A and B. Only Case C returned `no_change`.

---

## 1. Invariants preserved

| Check | Before | After |
|---|---|---|
| Distillation chapter SHA-256 | `0652cd1f1fbf3eda0108b4720c96c43e5b5699a179bfeaa42c29c7e98eb0f539` | `0652cd1f1fbf3eda0108b4720c96c43e5b5699a179bfeaa42c29c7e98eb0f539` |
| Existing proposal `rs-20992e3440e34a85` | `pending`, source `0652cd1f...`, replacement `755c8e58...` | `pending`, same source/replacement, `approval_recorded: false`, `applied: {}` |
| Isolated book working tree | clean | clean |
| Mission project ledger cap | `$5.00` | `$5.00` |
| Mission reserved | `$0.00` | `$0.00` |

The existing pending proposal was not touched. The browser and Stephanie runs created three additional pending records in the same Workbench conversation, `20261203-180010-e14c`:

- browser Case A: `rs-479d25b7241c4522`
- failed Stephanie message 95 duplicate: `rs-e49a8f18f427485c`
- clean Stephanie retry: `rs-f8329623562c44bb`

All four remain pending. `rs-e49a...` is explicitly acknowledged as a duplicate created by a failed turn; it is not withdrawn or rejected. No approval, apply, undo, Writer validation, commit, push, purchase, publication, or manuscript edit was performed.

Unrelated uncommitted work was preserved: the REIN frontend/backend files, `Toast.tsx`, `styles.css`, `scripts/app-lifecycle.ps1`, and `config/sis_assistant_01.yaml` were not edited by this task.

---

## 2. Files changed or created

### Mission

- `backend/mission_control/editorial_ai.py`
  - Added `CRITIQUE_RECOMMENDATIONS` including `no_change`.
  - Added `_validated_critique`, requiring:
    - `issues` as a list of strings;
    - `meaning_preserved`, `protected_content_preserved`, `genuinely_preferable` as booleans;
    - `clarity`, `technical_accuracy`, `reader_comprehension`, `authorial_voice`, `formatting` as integers 1-5;
    - `recommendation` as a string in `accept|revise|reject|no_change`;
    - `accept` requires meaning, protected content, and genuine preferability all true;
    - `no_change` cannot claim genuine preferability.
  - Replaced the short critic prompt with the explicit rubric and a no-change instruction.
  - Replaced the generic generator prompt with an editorial-objective prompt that requires a diagnosis, the smallest substantive edit, and a trade-off rationale; source text remains an untrusted JSON string.
  - Kept the existing protected-content, source-hash, capture, span, and proposal-binding paths unchanged.
- `backend/tests/test_editorial_ai.py`
  - Added 20 deterministic tests for `no_change`, all existing recommendations, out-of-range/non-integer rubric values, wrong boolean types, malformed issues, list/object recommendations, cross-field consistency, and non-object responses.
- `frontend/src/features/review-studio/EditorialWorkbench.tsx`
  - Extended the critique display type and added a rubric line plus `genuinely_preferable`.
- `frontend/src/test/EditorialWorkbench.test.tsx`
  - Updated fixtures and added an assertion that the rubric renders.
- `docs/programmes/ARTIFACT-REVIEW/AR-06-ACCEPTANCE.md`
  - Added the AR-06-FINAL gate table; the AR-06-CLOSE section remains as prior evidence.
- `docs/acceptance/AR-06-FINAL/REPORT.md`
- `docs/acceptance/AR-06-FINAL/*.png`, `*.json`

### Stephanie

- `stephanie/tools/mission_books.py`
  - `_compact_editorial_result` now preserves `clarity`, `technical_accuracy`, `reader_comprehension`, `authorial_voice`, `formatting`, `genuinely_preferable`, and `recommendation` from the critique tool.
  - `mission_read_current_chapter` summary now states that it returns identity/freshness metadata only and that `mission_search_current_chapter` must be used for passages.
- `sis/services/worker_chat.py`
  - Prevalidates every tool-call identity in a model list before executing any tool. A valid first call followed by an invalid/duplicate ID now raises `TOOL_CALL_ID_INVALID` with no tool side effect.
  - Distinguishes read-only tools from side-effecting tools. Repeated read-only IDs across model calls reuse the cached result with a unique trace ID; repeated side-effecting IDs are rejected before execution.
  - `_tool_manifest` excludes `mission_read_current_chapter` for editorial/passage requests (`passage`, `find`, `explain`, `improve`, `rewrite`, `editorial`, `critique`, `alternatives`, `retain`) while keeping it for ordinary chapter-identity requests.
- `tests/test_mission_books_tools.py`
  - Updated the critique fixture and added assertions for the rubric fields.
- `tests/test_worker_chat.py`
  - Added `test_duplicate_tool_call_id_prevents_retention_side_effect`, which asserts the retention registry is never called when a valid retention call is followed by a duplicate ID.
  - Added `test_editorial_manifest_hides_metadata_reader_but_identity_manifest_keeps_it` and updated the older manifest test to use a plain identity prompt for the read tool.

No Workbench proposal/admission code was changed. The existing `mission_generate_review_studio_alternatives`, `mission_critique_review_studio_candidate`, and `mission_retain_pending_review_studio_proposal` tool paths were reused.

---

## 3. Tests and build - actual commands and counts

### Mission focused backend

```powershell
cd C:\Projects\mission
$env:PYTHONPATH='backend'
python -m pytest backend/tests/test_editorial_ai.py backend/tests/test_editorial_ai_routing.py -q --aitest-mode=off
```

- Before changes: **12 passed**, 2 warnings, 5.83s.
- After the initial contract extension: **26 passed**, 2 warnings, 12.58s.
- After the review corrections: **32 passed**, 2 warnings, 9.09s.
- Warnings: `CallSpec2` deprecation and an unknown `timeout` pytest config option.

### Mission frontend (earlier evidence; not rerun in the correction pass)

```powershell
cd C:\Projects\mission\frontend
npx vitest run src/test/EditorialWorkbench.test.tsx src/test/ReviewStudioPage.test.tsx
```

- **2 files passed, 16 tests passed**, 6.75s, before the review corrections.
- The production build was **not** rerun during the correction pass because REIN was concurrently using it.

### Stephanie focused tools

```powershell
cd C:\Projects\stephanie
.\venv\Scripts\python.exe -m pytest tests/test_mission_books_tools.py -q
```

- **14 passed**, 0.40s.

### Stephanie worker-chat test

```powershell
cd C:\Projects\stephanie
.\venv\Scripts\python.exe -m pytest `
  tests/test_worker_chat.py::test_repeated_read_only_id_across_model_calls_reuses_cache_and_continues `
  tests/test_worker_chat.py::test_repeated_side_effect_id_across_model_calls_is_rejected `
  tests/test_worker_chat.py::test_duplicate_tool_call_id_prevents_retention_side_effect `
  tests/test_worker_chat.py::test_editorial_manifest_hides_metadata_reader_but_identity_manifest_keeps_it -q
```

- **4 passed**, 0.61s.

```powershell
cd C:\Projects\stephanie
.\venv\Scripts\python.exe -m pytest `
  tests/test_worker_chat.py::test_worker_tool_manifest_is_scoped_to_user_intent `
  tests/test_worker_chat.py::test_editorial_manifest_hides_metadata_reader_but_identity_manifest_keeps_it -q
```

- **2 passed**, 0.57s.

```powershell
cd C:\Projects\stephanie
.\venv\Scripts\python.exe -m pytest tests/test_worker_chat.py -q
```

- **27 passed, 1 failed** after the read-only reuse correction.
- Failing test: `test_large_tool_result_is_compacted_for_continuation_without_losing_current_request`.
- Assertion: continuation did not contain `"tool result excerpt"`.
- This test exercises `worker_chat.py`'s pre-existing excerpt boundary; it is recorded separately and was not changed by this correction.

No frontend production build was run during the correction pass; no other build command was run.

---

## 3a. Correction pass after independent review

The independent review returned FAIL as an acceptance claim. The following concrete defects were corrected:

1. **Undisclosed duplicate proposal.** `rs-e49a8f18f427485c` is now disclosed in this report, the canonical acceptance record, `AR-06-FINAL-EVIDENCE.json`, `stephanie-acceptance.json`, and `cases.json`. It was created by failed message 95 (`tool_call_id_invalid`) after retention had already executed. It remains `pending`, source `0652cd1f...`, replacement `fcc4f958...`, approval false, `applied: {}`; it was not withdrawn or rejected.
2. **Stephanie gate.** Changed to **NOT MET**. The live evidence shows repeated retrieval, two `tool_call_id_invalid` failures (messages 90 and 95), and success only with operator-shaped prompts and a second conversation.
3. **Unhashable recommendation.** `_validated_critique` now checks `isinstance(recommendation, str)` before set membership, and rejects list/object values without raising `TypeError`. Cross-field checks were added: `accept` requires meaning/protected/preferability true; `no_change` requires preferability false.
4. **Failed-turn side effect.** `sis/services/worker_chat.py` now validates every tool-call ID in the model's list before executing any tool. A duplicate ID after a valid retention call raises `TOOL_CALL_ID_INVALID` with no registry call. The new test `test_duplicate_tool_call_id_prevents_retention_side_effect` passes.
5. **Read-tool semantics.** The `mission_read_current_chapter` summary now says it returns identity/freshness metadata only and directs passage retrieval to `mission_search_current_chapter`.
6. **Evidence accuracy.** Message 90 is corrected to alternative 3 (`99723d49...`); message 95's duplicate retention is disclosed; the budget evidence now includes all nine Mission calls, including `wrq_401d0a74...`; failed-turn chat ledger calls were added to `stephanie-acceptance.json`.

No proposal was approved, applied, undone, withdrawn, rejected, or otherwise modified during this correction pass.

---

## 4. Extended critique contract

The live critique response now has this shape:

```json
{
  "issues": ["..."],
  "clarity": 1,
  "technical_accuracy": 1,
  "meaning_preserved": true,
  "reader_comprehension": 1,
  "authorial_voice": 1,
  "formatting": 1,
  "protected_content_preserved": true,
  "genuinely_preferable": false,
  "recommendation": "accept|revise|reject|no_change"
}
```

`no_change` means the original is preferable, or the edit is merely different rather than better; it is not an error and does not imply approval of the original beyond the editorial judgment. The generator still returns exactly three distinct candidates because that is the existing candidate contract; the critic is the path that can return `no_change`.

Cross-field rules:

- `accept` requires `meaning_preserved`, `protected_content_preserved`, and `genuinely_preferable` all true.
- `no_change` requires `genuinely_preferable` false.
- `revise` and `reject` are not over-constrained; they may combine any boolean flags and rubric scores.

The deterministic tests reject:

- non-object critique output;
- missing or non-list `issues`;
- non-string issues;
- non-boolean `meaning_preserved`, `protected_content_preserved`, `genuinely_preferable`;
- scores outside 1-5, non-integers, booleans, and nulls;
- `recommendation` outside the four-value set, including list/object values that would otherwise be unhashable;
- inconsistent `accept` and `no_change` flag combinations.

The protected-content check remains both:
1. the deterministic candidate validation in `_validated_candidates`, which preserves quoted/code/link/number spans; and
2. the critic's `protected_content_preserved` judgment.

These can disagree; Case B is an example.

---

## 5. Browser-driven acceptance (actual Mission Control UI)

**Harness:** Playwright `chromium-1255`, Chrome/Chromium 159.0.8154.6, headless, viewport 1600x1200, against `http://127.0.0.1:8790`.

**URL:**

```text
http://127.0.0.1:8790/review-studio?project=ar04a-r2-isolated-distillation&chapter=06-chapter.md
```

**Workflow actually performed:**

1. Review Studio loaded the supported book and chapter `Response-Based and Logit Distillation`.
2. Clicked the rendered source paragraph with `data-source-start="2277"` and `data-source-end="2654"`.
3. The UI displayed:
   - ALIVE body span 2277-2654 (377 code points);
   - selected text SHA-256 `0ce09fea3fe1dbeb355b255ff762afe4c1d3cfaab808b7dd6a5b11ea33388e29`;
   - source SHA-256 `0652cd1f1fbf3eda0108b4720c96c43e5b5699a179bfeaa42c29c7e98eb0f539`;
   - capture `5b1eb8aa-9645-4de3-86a9-38eadacdcaaa`.
4. Set operation `simplify` and instruction:

   > Simplify this paragraph so a first-year graduate reader can follow the distinction without losing the technical claim that response and logit distillation overlap. Do not add new claims.

5. Clicked **Generate alternatives**.
6. Reviewed all three candidates; selected Alternative 2 (the second candidate), then clicked **Run independent critique**.
7. Clicked **Retain durable Workbench proposal** after the commission's explicit authorisation. This created a pending proposal; it did not approve or apply it.
8. Opened the authoritative Review Studio readback URL for the retained proposal.

**Generation:**

| Field | Value |
|---|---|
| Worker request | `wrq_acf0eb0b3c80b7425ae8f6f013d7e0a4` |
| Execution | `254f6022-be36-486d-8566-17b6dbfa1760` |
| Route / observed | `default_deepseek_go` / `deepseek-v4.1-flash` |
| Status | `SUCCEEDED` |
| Tokens | 375 input, 3,059 output, 3,434 total (2,654 reasoning) |
| Latency | 26,562 ms |
| Cost | **$0.00189165** estimate |
| Candidate hashes | `9e784007...`, `75f7e49e...`, `b61f2a5a...` |

Three alternatives (all unaccepted until the explicit retain):

1. `The two labels overlap because a probability vector is a function of the logits. A chapter that treated them as unrelated families would invent a boundary that does not exist. The useful distinction is not "response versus logit" as different mechanisms. It lies in which representation is matched, what invariance that representation has, and what information the objective ignores.`
   - SHA-256 `9e7840074726665fdb5f0af298221b2929721571c28968db2bdbd336226c9ba7`
2. `Response and logit distillation overlap because a probability vector is a function of the logits. A chapter that treated them as unrelated families would invent a boundary that does not exist. The useful distinction is not "response versus logit" as different mechanisms; it is which representation is matched, what invariance that representation has, and what information the objective ignores.`
   - Selected. SHA-256 `75f7e49e5278e87973123fbbbd372e35d34678ca54d5c6092ac5066f6d90a192`
3. `Because a probability vector is a function of the logits, the two labels overlap. A chapter that treated them as unrelated families would invent a boundary that does not exist. The useful distinction is not "response versus logit" as different mechanisms. Instead, it is what representation is matched, what invariance that representation has, and what information the objective ignores.`
   - SHA-256 `b61f2a5a1113b85175ded6a88531ce7a45775519567e182b6250d1ea5a1ff7da`

**Independent critique:**

| Field | Value |
|---|---|
| Worker request | `wrq_7121b80599dc577715372bb8df93bfdc` |
| Execution | `cdd0d593-c222-40f9-acdc-a068c50f3f34` |
| Route / observed | `default_luna_go` / `gpt-6-luna` |
| Status | `SUCCEEDED` |
| Tokens | 459 input, 1,285 output, 1,744 total (1,197 reasoning) |
| Latency | 9,668 ms |
| Cost | **$0.00068840-$0.00105555** estimate (tier unknown) |
| Candidate SHA-256 | `75f7e49e...` |
| Recommendation | `revise` |
| Meaning preserved | `true` |
| Protected content preserved | `true` |
| Genuinely preferable | `false` |
| Rubric | clarity 4, technical accuracy 4, reader comprehension 4, authorial voice 4, formatting 5 |

Actual issue:

> Changes the claim from overlap between two labels to overlap between distillation methods, which is broader than the original.

**Pending proposal:**

| Field | Value |
|---|---|
| Workbench conversation | `20261203-180010-e14c` |
| Proposal | `rs-479d25b7241c4522` |
| Status | `pending` |
| Bound source | `0652cd1f...` |
| Generation ancestor | `75f7e49e...` |
| Replacement / critique candidate | `75f7e49e...` |
| Workbench checks | 7/7 pass (proposal valid, structure unchanged, only target changed, numbers/links/code spans preserved, 58 -> 59 words) |
| Writer validation | not run |
| Approval | not recorded |
| `applied` | `{}` |

**Important:** the browser retained Alternative 2 even though the independent critic recommended `revise` and said it was not genuinely preferable. The retention was authorised, but the edit was not editorially endorsed. This is exactly the distinction between operational and editorial acceptance.

**Screenshots:**

- `01-selected-case-a.png` - selected paragraph, span, hashes, source identity.
- `02-case-a-generated-alternatives.png` - all three candidates.
- `03-case-a-critique.png` - issues, recommendation, rubric, reviewer.
- `04-case-a-pending-retained.png` - retained proposal status in the workbench.
- `05-pending-proposal-readback.png` - authoritative Workbench readback with original and pending replacement.

Machine-readable browser evidence: `browser-acceptance.json` (request bodies and responses for generate/critique/proposals).

---

## 6. Stephanie conversational acceptance (actual live interface) - NOT MET

**Gate status: NOT MET.** The interface can call the tools, but it did not meet the conversational gate: repeated retrieval, two failed turns, a reused call id, and a tool/continuation-limit failure after generation; the earlier success required operator-shaped single-tool prompts and a second conversation.

**Harness:** Playwright against `http://127.0.0.1:9000`, owner-directed no-password loopback mode. Three conversations were used:

- **#30** `AR-06-FINAL conversational acceptance`
- **#31** `AR-06-FINAL Stephanie pending retention`
- **#32** `AR-06-FINAL natural-language retrieval` (optional post-correction rerun)

#30 and #31 selected Mission project `ar04a-r2-isolated-distillation` in the UI; #32 resolved `distillation` by title. The model was `worker/default_luna_go`, observed as `gpt-6-luna`.

### Turn-by-turn result

| Conversation / message | Request | Actual result | Tool calls | Worker requests |
|---|---|---|---|---|
| #30 msg 86/87 | Retrieve and explain the passage at 6699-7155, then generate/critique | **Failed closed:** three reads, then `mission_read_current_chapter` repeated; assistant returned the repeated-tool fallback instead of an explanation | `mission_read_current_chapter`, `mission_search_current_chapter`, `mission_read_current_chapter` (repeat) | `wrq_8fe9dc29...`, `wrq_e8983f32...`, `wrq_43b4ceb5...` |
| #30 msg 88/89 | Corrective turn with explicit offsets and generation instruction | **Generation succeeded** (`wrq_af11f1b9...`); after generation the model searched again and repeated the generation request; assistant returned the generation result without the requested critique/answer | `mission_search_current_chapter`, `mission_generate_review_studio_alternatives`, `mission_search_current_chapter`, then cached repeat | `wrq_2e5e8eca...`, `wrq_3c3899de...`, `wrq_35e890ee...` |
| #30 msg 90 (failed) | Prompt said alternative 2, but the quoted text was alternative 3 (`99723d49...`); idempotency key `ar06-final-stephanie-crit-01` | **HTTP 502** `WorkerChatError`, evidence `tool_call_id_invalid`; no assistant message. The Mission ledger nevertheless settled critique `wrq_401d0a74...` for candidate `99723d49...`; the failed turn has no tool trace | no tool trace persisted | `wrq_4e10aec9...`, `wrq_cd55163b...` in the chat ledger |
| #30 msg 91/92 | Single-tool critique of alternative 2 (`fcc4f958...`) with exact JSON and `crit-02` | **Succeeded.** Critic returned the new rubric and recommendation `revise` | `mission_critique_review_studio_candidate` | `wrq_9af9f4dd...`, `wrq_4a1e3eba...`; tool request `wrq_2329a444...` |
| #30 msg 95 (failed) | Explicit request to retain alternative 2 with idempotency key `ar06-final-stephanie-proposal-01` | **HTTP 502** `WorkerChatError`, evidence `tool_call_id_invalid`; no assistant message and no tool trace. The retention had already executed and created duplicate proposal `rs-e49a8f18f427485c`, still `pending` | no tool trace persisted | `wrq_62c75d88...`, `wrq_cb7fe681...` in the chat ledger |
| #30 msg 93/94 | Explain the original and confirm the source hash, no tools | **Partial:** confirmed source SHA-256 `0652cd1f...`; declined to explain because the saved artifact locator contained only offsets/hashes, not the full original text | none | `wrq_f76de2f9...` |
| #31 msg 96/97 | Explicit request to retain the exact critiqued alternative as pending | **Succeeded.** Proposal `rs-f8329623562c44bb`, status `pending` | `mission_retain_pending_review_studio_proposal` (`retain1`) | `wrq_bb3007bc...`, `wrq_1be5d672...`; tool request `wrq_bb3007bc...` |
| #31 msg 98/99 | Read back the pending proposal | **Succeeded for status:** `pending`, `approval_recorded: false`, `application_recorded: false`, `currently_applied: false`. The compact read tool omitted source/replacement hashes | `mission_get_review_studio_proposal` (`read-proposal`) | `wrq_a70cb48b...`, `wrq_248ca4f7...` |
| #31 msg 100/101 | Search once, then explain the passage and name its weakest claim | **Succeeded.** One search, then a correct explanation and weakest-claim identification | `mission_search_current_chapter` (`search1`) | `wrq_c8c46238...`, `wrq_db115ca8...` |

### Actual successful critique (Case B)

Critiqued candidate (Alternative 2 from the generation, SHA-256 `fcc4f958...`):

> Because a constant \(c\) added to every teacher logit cancels in the softmax, it is a harmless common offset for the teacher's probability predictions; raw-logit MSE nevertheless penalizes it. A student can therefore drive probability mismatch to zero while still incurring positive raw-logit loss. The two objectives diverge unless the raw logits carry confidence or calibration information that the probabilities do not.

Critique response:

```json
{
  "issues": [
    "The final “unless” clause implies the objectives stop diverging when raw logits carry confidence or calibration information; they remain distinct objectives, even if that information makes the offset useful."
  ],
  "clarity": 4,
  "technical_accuracy": 3,
  "meaning_preserved": false,
  "reader_comprehension": 4,
  "authorial_voice": 4,
  "formatting": 5,
  "protected_content_preserved": false,
  "genuinely_preferable": false,
  "recommendation": "revise"
}
```

The critic was not rewarding the rewrite: it rejected the candidate's final clause, and it marked the candidate as not genuinely preferable. The Workbench structural checks nevertheless passed (numbers/links/code spans preserved), so the critic's `protected_content_preserved: false` is a model judgment that conflicts with the deterministic structural check. It is reported, not overridden.

### Actual retention and readback

Retention tool result:

```json
{
  "status": "proposal_retained",
  "review_studio_url": "http://127.0.0.1:8790/review-studio?project=ar04a-r2-isolated-distillation&chapter=06-chapter.md&proposal_conversation_id=20261203-180010-e14c&proposal_id=rs-f8329623562c44bb",
  "source": {"sha256": "0652cd1f...", "capture_ref": "5b1eb8aa-...", "source_mode": "live"},
  "generation": {"worker_request_id": "wrq_af11f1b9c7e3ac764aaf22d93eed809a", "model": "deepseek-v4.1-flash", "candidate_sha256": "fcc4f958..."},
  "critique": {"worker_request_id": "wrq_2329a4447f069e17ef724e3bf13995b0", "model": "gpt-6-luna", "candidate_sha256": "fcc4f958..."},
  "workbench": {"conversation_id": "20261203-180010-e14c", "proposal": {"id": "rs-f8329623562c44bb", "status": "pending"}},
  "budget": {"cap_usd": 5.0, "estimated_usd": 0.0218056, "reserved_usd": 0.0}
}
```

Mission's authoritative readback confirms `rs-f8329623562c44bb` is `pending`, approval false, `applied: {}`, source `0652cd1f...`, replacement `fcc4f958...`.

**Acknowledged duplicate:** failed message 95 had already executed the same retention with idempotency key `ar06-final-stephanie-proposal-01` before it raised `tool_call_id_invalid`. That created `rs-e49a8f18f427485c`, also `pending`, source `0652cd1f...`, replacement `fcc4f958...`, approval false, `applied: {}`. It is disclosed here as a failed-turn side effect and is left pending; it was not withdrawn or rejected.

### Retrieval/explanation success

#31 msg 101, after exactly one `mission_search_current_chapter` call:

> The passage explains that adding the same constant to every teacher logit leaves the softmax probabilities unchanged but changes raw-logit MSE, so matching logits is not the same objective as matching probabilities. Its weakest claim is that the offset may carry information about confidence or calibration: under softmax, the offset alone changes neither probabilities nor probability-based confidence or calibration. Source: current `06-chapter.md` (capture `5b1eb8aa-...`); no source path or observation time was supplied.

This is a correct explanation of the actual passage and a correct identification of its weakest claim.

### Optional natural-language rerun (after corrections)

A new conversation **#32** `AR-06-FINAL natural-language retrieval` was run after the tool-ID prevalidation and read-tool summary changes, with no operator-shaped tool instructions:

> In the registered Distillation book, chapter 06-chapter.md, find and explain the passage about raw-logit MSE not being shift invariant. What is its weakest claim?

It succeeded in one turn:

- `mission_resolve_registered_book` resolved `distillation` (not the isolated `ar04a-r2-isolated-distillation`).
- `mission_search_current_chapter` returned the passage at 6699-7155.
- No repeated retrieval occurred.
- The assistant explained the shift-invariance point and identified the confidence/calibration qualification as the weakest claim.
- Worker requests: `wrq_4db3777f...`, `wrq_83d26d7c...`, `wrq_9bb61f7a...`; high estimate **$0.00199330**.

The model chose a different registered book with the same chapter/source SHA-256 (`0652cd1f...`) but a different capture (`04e03eb3-9136-4879-959f-8976c397101d`). This single success does **not** change the Stephanie gate: the earlier repeated-read and two failed-turn results remain part of the acceptance record. Screenshot: `14-stephanie-natural-language.png`; details: `natural-language-rerun.json`.

### Full natural-language editorial attempt — FAILED (chat #33)

A fresh conversation **#33** `AR-06-FINAL natural-language editorial` was created with no Mission project preselected. The prompt was normal prose, with no single-tool or exact-JSON instruction:

> Please work from the real registered Distillation book, chapter 06-chapter.md. Find the passage about raw-logit MSE not being shift invariant, explain its argument and weakest claim, propose a substantive editorial improvement to that passage, critique the improvement independently, and recommend whether to retain, revise, or adopt it. Stop after the recommendation; do not create a proposal yet.

**Actual result: FAILED.** The model resolved the book and searched successfully, then repeated `mission_read_current_chapter`; the harness stopped with the repeated-tool fallback before generation, critique, or a final recommendation.

Actual tool trace:

1. `mission_resolve_registered_book` — resolved `distillation`.
2. `mission_read_current_chapter` — returned identity/freshness metadata for `distillation` / `06-chapter.md`.
3. `mission_search_current_chapter` — returned the requested passage at 6699-7155.
4. `mission_read_current_chapter` — repeated the same arguments; the repeated-tool guard fired.

There was no `tool_call_id_invalid` in this attempt, but the repeated-retrieval failure is exactly the open gate. No generation, critique, retention, or proposal was performed.

- Source: project `distillation`, chapter `06-chapter.md`, capture `04e03eb3-9136-4879-959f-8976c397101d`, source SHA-256 `0652cd1f...`, passage 6699-7155, passage SHA-256 `34e76487...`.
- Worker requests: `wrq_01aad90d...`, `wrq_7cc4cab2...`, `wrq_654c9b05...`.
- High estimate: **$0.00239355**.
- Screenshot: `15-stephanie-natural-editorial.png`; details: `natural-language-editorial-attempt.json`.

**Gate decision:** remains **NOT MET**. The smallest remaining corrective action was to prevent the editorial path from calling `mission_read_current_chapter` again after `mission_search_current_chapter` has returned the relevant passage. That action was implemented in the follow-up manifest experiment below.

### Manifest corrective action — chat #34

`_tool_manifest` was changed so editorial/passage requests exclude `mission_read_current_chapter` while still exposing resolve, chapter listing, passage search, generation, critique, and retention. A focused test asserts the editorial prompt exposes search/generation/critique/retention but not the metadata reader, and a plain chapter-identity prompt still exposes the reader.

A fresh conversation **#34** `AR-06-FINAL natural-language editorial 34` was run with the exact same normal prompt as #33 and no project preselection. The prompt contained no operator-shaped “call exactly once” or exact-JSON instructions.

**Actual result: FAILED — but the manifest change itself worked.** The model never requested `mission_read_current_chapter`. Its three model calls requested:

1. `mission_resolve_registered_book` (`resolve-distillation`) — resolved `distillation`.
2. `mission_list_book_chapters` (`list-distillation-chapters`).
3. `mission_resolve_registered_book` again, reusing the **same call id** `resolve-distillation`.

The prevalidation added in the prior correction caught the duplicate call id and raised `TOOL_CALL_ID_INVALID` before executing the third list. No generation, critique, recommendation, or retention occurred.

- Worker requests: `wrq_e782790611b0764945a287f2e5ca4092`, `wrq_7726e267c535dff0eadc9dfb1e149bd2`, `wrq_1ae462b3ec93dd75bfa36940457bf168`.
- High estimate: **$0.00191355**.
- Source: project `distillation`, chapter `06-chapter.md`; the turn did not reach passage search, so no capture or passage hash was established.
- Screenshot: `16-stephanie-natural-editorial-34.png`; details: `natural-language-editorial-attempt-34.json`.

**Gate decision after #34:** remains **NOT MET**. The manifest visibility defect is fixed (no read call was made), but the model reuses call IDs across model calls within the same turn. The smallest remaining corrective action is to make tool-call IDs unique across the turn (or reject duplicate IDs before dispatching the next model call). This was not implemented in this pass.

### Read-only reuse fix — chat #35

`worker_chat.py` now distinguishes read-only tools from side-effecting tools:

- repeated read-only IDs across model calls are allowed and served from `tool_result_cache`, with a unique trace ID (`call_id:model_call_index`);
- repeated side-effecting IDs across model calls remain rejected before execution;
- duplicate IDs within one model list remain rejected before any tool executes.

Focused tests:

- `test_repeated_read_only_id_across_model_calls_reuses_cache_and_continues` — **passed**.
- `test_repeated_side_effect_id_across_model_calls_is_rejected` — **passed**.
- `test_duplicate_tool_call_id_prevents_retention_side_effect` — **passed**.
- `test_editorial_manifest_hides_metadata_reader_but_identity_manifest_keeps_it` — **passed**.
- `test_mission_books_tools.py` — **14 passed**.
- Full `test_worker_chat.py` — **27 passed, 1 failed** (known pre-existing excerpt test).

A fresh conversation **#35** `AR-06-FINAL natural-language editorial 35` was run with the same normal prompt and no project preselection. The manifest fix worked: no `mission_read_current_chapter` call occurred. The read-only reuse path was not needed in this turn, so it was not exercised live.

**Actual result: FAILED before critique/recommendation.**

Tool calls:

1. `mission_resolve_registered_book` — resolved `distillation`.
2. `mission_search_current_chapter` — returned the passage.
3. `mission_generate_review_studio_alternatives` — **succeeded**, worker `wrq_0f6940ecbbe7a778e951b435760a3e97`, three alternatives.
4. `mission_search_current_chapter` — searched again.
5. `mission_search_current_chapter` — searched again.
6. `mission_generate_review_studio_alternatives` — rejected by the 5-call per-turn tool limit.
7. `mission_search_current_chapter` — rejected by the same limit.
8. `mission_resolve_registered_book` — rejected by the continuation limit.

The assistant returned only:

> I reached the configured continuation limit before I could finish. No further model call was made.

No critique was run, no recommendation was made, and no proposal was created.

- Source: project `distillation`, chapter `06-chapter.md`, capture `04e03eb3-9136-4879-959f-8976c397101d`, source SHA-256 `0652cd1f...`, passage 6699-7155, passage SHA-256 `34e76487...`.
- Generation: `wrq_0f6940ecbbe7a778e951b435760a3e97`, execution `9095b467-79e5-48b2-86ac-1dc07724721f`, `$0.0026037`.
- Chat worker requests: `wrq_31caf73c...`, `wrq_2e057183...`, `wrq_914f4006...`, `wrq_599afa13...`, `wrq_bc9e6178...`, `wrq_0c87b414...`, `wrq_e8f09326...`.
- Chat high estimate: **$0.00598845**.
- Screenshot: `17-stephanie-natural-editorial-35.png`; details: `natural-language-editorial-attempt-35.json`.

**Gate decision after #35:** remains **NOT MET**. The manifest and read-only-reuse defects are fixed/tested, but the natural-language editorial sequence still does not complete: the model spends the bounded tool budget on extra searches after a successful generation, then hits the continuation limit before critique. The smallest remaining corrective action is to bound/route the editorial sequence so a successful generation is followed by critique rather than repeated searches; that action was not implemented in this pass.

### What this proves and what it does not

- It proves the live Stephanie interface can call the deterministic Mission editorial tools: `mission_search_current_chapter`, `mission_generate_review_studio_alternatives`, `mission_critique_review_studio_candidate`, `mission_retain_pending_review_studio_proposal`, and `mission_get_review_studio_proposal`.
- It proves a real follow-up can refer to a prior alternative by hash and continue the conversation.
- It proves source freshness is revalidated: the generation, critique, retention and readback all bind to `0652cd1f...` and the same capture.
- It does **not** prove the loop is robust without operator-shaped prompts. The first retrieval turn repeated reads; messages 90 and 95 both failed on `tool_call_id_invalid`; message 90 executed a critique before failing; message 95 executed retention and created duplicate `rs-e49a...` before failing; the first alternative-generation turn did not reach a final answer; and the original-text explanation had to be done in a later clean turn. Chat #33 repeated retrieval before generation; #34 avoided read but reused a call id; #35 avoided read and completed one generation, but exhausted the tool/continuation budget on extra searches before critique. Those are recorded as limitations, not hidden.
- The duplicate-retention side effect is now addressed by prevalidating all tool-call IDs before any tool executes; the new test proves the retention registry is not called for a valid-retention-plus-duplicate-ID list.

**Screenshots:**

- `07-stephanie-editorial-turn.png` - chat #30 after the generation turn, including the earlier repeated-read failure.
- `08-stephanie-critique-turn.png` - successful rubric critique.
- `09-stephanie-continuation.png` - continuation turn that confirmed the source hash but declined the missing-text explanation.
- `10-stephanie-retain.png` - chat #31 pending retention.
- `11-stephanie-proposal-readback.png` - chat #31 proposal readback.
- `12-stephanie-retrieval-explanation.png` - chat #31 one-search explanation.
- `13-stephanie-proposal-readback.png` - Review Studio authoritative readback of `rs-f8329623562c44bb`.
- `14-stephanie-natural-language.png` - natural-language retrieval rerun.
- `15-stephanie-natural-editorial.png` - failed full natural-language editorial attempt (#33).
- `16-stephanie-natural-editorial-34.png` - manifest-fix attempt (#34), still failed on duplicate call id.
- `17-stephanie-natural-editorial-35.png` - read-only-reuse attempt (#35), generated once then hit the tool/continuation limit before critique.

Machine-readable chat/tool evidence: `stephanie-acceptance.json` and `natural-language-rerun.json`.

---

## 7. Editorial usefulness - three bounded cases

All passages are from the isolated Distillation chapter, `06-chapter.md`, source SHA-256 `0652cd1f1fbf3eda0108b4720c96c43e5b5699a179bfeaa42c29c7e98eb0f539`, capture `5b1eb8aa-9645-4de3-86a9-38eadacdcaaa`. No manuscript text was changed.

### Case A - unnecessarily complicated explanation

**Source:** ALIVE Markdown body 2277-2654; selected SHA-256 `0ce09fea3fe1dbeb355b255ff762afe4c1d3cfaab808b7dd6a5b11ea33388e29`.

Original:

> The two labels overlap because a probability vector is a function of the logits.
> A chapter that treated them as unrelated families would invent a boundary that
> does not exist. The useful distinction is not "response versus logit" as
> different mechanisms. It is the representation being matched, the invariance
> that representation has, and the information the objective ignores.

**Objective:** simplify for a first-year graduate reader without losing the overlap claim or adding claims.

**Generated alternatives:** see Section 5. The chosen alternative 2 is more explicit about "Response and logit distillation" and uses a semicolon to join the contrast.

**Critique:** clarity 4, technical accuracy 4, reader comprehension 4, authorial voice 4, formatting 5; meaning preserved true; protected content preserved true; genuinely preferable false; recommendation `revise`.

**Actual issue:** the edit broadened "the two labels" to "response and logit distillation", changing the scope of the overlap claim.

**Final recommendation:** `revise`. The edit is readable but not better enough to accept. It was retained only as a pending proposal at the operator's explicit request.

**Worker receipts:** generation `wrq_acf0eb0b...` / execution `254f6022...` / `deepseek-v4.1-flash` / $0.00189165; critique `wrq_7121b805...` / execution `cdd0d593...` / `gpt-6-luna` / $0.00068840-$0.00105555.

### Case B - identifiable conceptual weakness

**Source:** ALIVE Markdown body 6699-7155; selected SHA-256 `34e7648720669e6c8f58b53765eaed270f1e834269f0b3bb29cd99e0bf0e199f`.

Original:

> Raw-logit MSE is not shift invariant. Adding a constant \(c\) to every teacher
> logit leaves the teacher's softmax unchanged but changes the MSE. The student
> can reduce the probability mismatch to zero while still paying a positive
> raw-logit loss for an offset that has no effect on predictions. That is not
> necessarily wrong: the offset may carry information about confidence or
> calibration. It is, however, a different objective from probability matching.

The weakness is the unqualified claim that a common logit offset "may carry information about confidence or calibration": a constant added to every logit cancels in the softmax and changes neither the probabilities nor probability-based confidence/calibration. Any such information would have to live in the raw logits beyond the softmax, which the passage does not specify.

**Objective:** tighten the shift-invariance explanation and make the confidence/calibration exception conditional, without adding unsupported claims.

**Generated alternatives (Stephanie generation `wrq_af11f1b9...`):**

1. `Raw-logit MSE is not shift invariant. Adding a constant \(c\) to every teacher logit leaves the teacher's softmax unchanged but changes the MSE. The student can reduce the probability mismatch to zero while still paying a positive raw-logit loss for an offset that has no effect on the teacher's probabilities. That offset is harmless for prediction, but raw-logit MSE still penalizes it. If the raw logits carry confidence or calibration information that the probabilities do not, penalizing the offset targets more than probability matching; otherwise the objective is simply different.`
   - SHA-256 `677cc761f1039022fb907b4ff51e4c388660617718b565c37b0552613c3981e4`
2. `Because a constant \(c\) added to every teacher logit cancels in the softmax, it is a harmless common offset for the teacher's probability predictions; raw-logit MSE nevertheless penalizes it. A student can therefore drive probability mismatch to zero while still incurring positive raw-logit loss. The two objectives diverge unless the raw logits carry confidence or calibration information that the probabilities do not.`
   - Selected for critique. SHA-256 `fcc4f95870ac75138c990176c01f72d84cd04318740841353954e887ecea78a0`
3. `Shift invariance holds for the teacher's softmax, not for raw-logit MSE: adding \(c\) to every teacher logit leaves the teacher's probabilities unchanged but changes the MSE. Zero probability mismatch can therefore coexist with positive raw-logit loss from an offset that is prediction-irrelevant. This differs from probability matching unless the raw logits themselves carry confidence or calibration information absent from the probabilities.`
   - SHA-256 `99723d4916644543dc65a8f31e9f4bd947f66ab868be5c17c8ca02b505be2d6c`

**Critique:** see Section 6. Issues: the final "unless" clause still implies the objectives stop diverging when the logits carry confidence/calibration information; they remain distinct objectives. Rubric: clarity 4, technical accuracy 3, meaning preserved false, reader comprehension 4, authorial voice 4, formatting 5, protected content false, genuinely preferable false; recommendation `revise`.

**Final recommendation:** `revise`; the candidate should not be adopted as written. It was retained as pending proposals `rs-f8329623562c44bb` (clean retry) and `rs-e49a8f18f427485c` (failed message 95 side effect) only because the operator explicitly requested that exact alternative be retained. Both remain pending; neither was withdrawn, rejected, approved, or applied.

**Worker receipts:** generation `wrq_af11f1b9c7e3ac764aaf22d93eed809a` / execution `4c4bf347-d84c-4ca9-a5bb-3b11551dba31` / `deepseek-v4.1-flash` / 396 input, 3,013 output / 27,427 ms / $0.0018672. Critique `wrq_2329a4447f069e17ef724e3bf13995b0` / execution `0f6a21ea-fcf4-4402-b100-0ff52be0961b` / `gpt-6-luna` / 495 input, 1,124 output / 8,404 ms / $0.00061150-$0.00094200.

### Case C - strong passage where retaining the original may be preferable

**Source:** ALIVE Markdown body 13700-14004; selected SHA-256 `f5b6a946f667466c8bd91236b28f0d5e9573e2b3d87c67641819e17c5ffea7e5`.

Original:

> Standardisation is not temperature scaling. Temperature divides logits before
> softmax and changes the probability distribution. Standardisation transforms
> the logits before an MSE and does not define a probability distribution at all.
> The two operations can be combined, but they are not interchangeable.

**Objective:** assess for a concrete editorial defect; preserve it if no change is genuinely preferable; do not rewrite for stylistic preference or novelty.

**Generated alternatives:**

1. `Standardisation is not temperature scaling. Temperature divides logits before softmax and changes the probability distribution. Standardisation transforms the logits before an MSE loss and does not define a probability distribution at all. The two operations can be combined, but they are not interchangeable.`
   - SHA-256 `fc8860482ef22a8276ba0e4c124d3a40d9a656f3f8d79020490af6e0c212cec0`
2. `Standardisation is not temperature scaling. Temperature divides logits before softmax and changes the probability distribution. Standardisation transforms the logits before they are passed to an MSE loss and does not define a probability distribution at all. The two operations can be combined, but they are not interchangeable.`
   - SHA-256 `75dfe20c321540e06fbfa71456b1cad3baeec2b06dd227b65e10f4802322df09`
3. `Standardisation is not temperature scaling. Temperature divides logits before softmax and changes the probability distribution. Standardisation transforms the logits before MSE is computed and does not define a probability distribution at all. The two operations can be combined, but they are not interchangeable.`
   - SHA-256 `9a67169602500d284ff5f6b24dc76e0a04f4c537c24d53a3284f5deddc92ca14`

The generator identified a minor ellipsis ("before an MSE") and offered three ways to name the loss. These are real alternatives, not paraphrases.

**Critique of candidate 1:**

```json
{
  "issues": [],
  "clarity": 5,
  "technical_accuracy": 5,
  "meaning_preserved": true,
  "reader_comprehension": 5,
  "authorial_voice": 5,
  "formatting": 5,
  "protected_content_preserved": true,
  "genuinely_preferable": false,
  "recommendation": "no_change"
}
```

**Final recommendation:** `no_change`. The original is already clear; the one-word "loss" addition is defensible but not genuinely preferable. This is a valid successful outcome and is not counted as a failure to generate an edit.

**Worker receipts:** generation `wrq_1f8cedc4b421f05cb139ac4fc53fb9ee` / execution `97afd1ce-07f2-4c92-b9e2-2b04e66c082e` / `deepseek-v4.1-flash` / 356 input, 8,881 output (8,490 reasoning) / 64,816 ms / $0.005382. Critique `wrq_6218745635434268fe5bbee934082d57` / execution `0f53fb16-4ee3-4f7c-809a-64d6abbcd981` / `gpt-6-luna` / 421 input, 654 output / 8,431 ms / $0.00036910-$0.00057470.

An exploratory generation on the "Centring..." paragraph (`wrq_aae3a3...`, $0.0021651) found a plausible ambiguity in "absolute values" and did not produce a no-change result. It is recorded as exploration cost; Case C uses the stronger "Standardisation is not temperature scaling..." paragraph.

### Editorial-usefulness summary

| Case | Classification | Final recommendation | Useful? | Retained? |
|---|---|---|---|---|
| A | Overcomplicated explanation | `revise` | Partially; clearer but broadened the claim | Yes, pending `rs-479d...`, explicit request only |
| B | Conceptual weakness | `revise` | Not as written; the critic found a remaining technical problem | Yes, pending `rs-f832...` and duplicate `rs-e49a...`, explicit request only |
| C | Strong passage | `no_change` | Yes; avoiding an unnecessary edit is the useful result | No |

---

## 8. Budget and settlement

### Mission editorial ledger

Cap **$5.00**, final estimated **$0.0325311**, reserved **$0.00**. All figures are allowance-equivalent estimates, not provider invoices; Worker quota state remains unknown.

Baseline before this task: **$0.013688** (AR-06-CLOSE).
AR-06-FINAL added **$0.0188431**.

| Item | Worker request | Estimate |
|---|---|---:|
| Browser Case A generation | `wrq_acf0eb0b...` | $0.00189165 |
| Browser Case A critique | `wrq_7121b805...` | $0.00105555 (high) |
| Stephanie Case B generation | `wrq_af11f1b9...` | $0.00186720 |
| Stephanie Case B successful critique | `wrq_2329a444...` | $0.00094200 (high) |
| Case C final generation | `wrq_1f8cedc4...` | $0.00538200 |
| Case C critique | `wrq_62187456...` | $0.00057470 (high) |
| **Successful case subtotal** | | **$0.01171310** |
| Orphan browser generation after the first browser attempt was interrupted | `wrq_cf8872d6...` | $0.00126525 |
| Message-90 critique `ar06-final-stephanie-crit-01` (candidate `99723d49...`; settled but the failed turn returned no chat result) | `wrq_401d0a74...` | $0.00109595 |
| Exploratory Case C generation | `wrq_aae3a3c4...` | $0.00216510 |
| Generation in failed natural-language attempt #35 | `wrq_0f6940ec...` | $0.00260370 |
| **Retry/exploration subtotal** | | **$0.00713000** |
| **Total added** | | **$0.01884310** |

The successful cases therefore cost **$0.0117131**; retries and exploration cost **$0.0071300**. No reservation remained at the end. `AR-06-FINAL-EVIDENCE.json` now lists all ten Mission calls, including `wrq_401d0a74...` and `wrq_0f6940ec...`; their sum is `$0.0188431`. The duplicate proposal `rs-e49a...` added no extra Worker call because it reused the existing settled generation and critique.

### Stephanie chat ledger (separate)

The chat profile has its own `$5.00` investigation ledger at `C:\Projects\stephanie\data\ar06-loop-chat-budget.sqlite3`.

- Conversation #30: 13 calls, high estimate **$0.01182480**.
- Conversation #31: 6 calls, high estimate **$0.00426385**.
- Conversation #32 (natural-language retrieval rerun): 3 calls, high estimate **$0.00199330**.
- Conversation #33 (full natural-language editorial attempt): 3 calls, high estimate **$0.00239355**.
- Conversation #34 (manifest-fix editorial attempt): 3 calls, high estimate **$0.00191355**.
- Conversation #35 (read-only reuse / final natural-language attempt): 7 calls, high estimate **$0.00598845**.
- Combined chat calls: 35 calls, high estimate **$0.02837750**.
- The chat page's investigation total after all attempts: **$0.193643 of $5.00** committed/reserved, including prior calls and two unknown-cost calls.

No budget cap was exceeded. The Mission ledger and the Stephanie chat ledger are separate; both are recorded.

---

## 9. Restart recovery, source integrity, and non-actions

### Restart recovery

- At 19:08 the Mission process was restarted with `scripts/app-lifecycle.ps1 -Application mission -Action restart -Headless`. The existing proposal `rs-20992e3440e34a85` read back as `pending`, source `0652cd1f...`, approval false, `applied: {}`; the ledger estimate remained $0.013688 and reserved $0.00.
- The environment subsequently restarted all services mid-task. Mission, Workbench, Worker, Writer, ALIVE, and Stephanie were restarted; the existing proposal and ledger were recovered again.
- The three created records during AR-06-FINAL (browser `rs-479d...`, failed-turn duplicate `rs-e49a...`, clean-retry `rs-f832...`) were **not** put through another restart. Their persistence is verified by Workbench readback, not by a new restart test. This is recorded as a limitation rather than claimed as a restart result.

### Source integrity

- Complete source file SHA-256 before and after: `0652cd1f1fbf3eda0108b4720c96c43e5b5699a179bfeaa42c29c7e98eb0f539`.
- ALIVE body SHA-256: `ba1ef58c82ef23ca2030aad4b6b65c2cf6d83a792963b8452602ac46fbcfd014`.
- Capture: `5b1eb8aa-9645-4de3-86a9-38eadacdcaaa`.
- All four pending proposals bind to the same source hash and capture.
- Isolated book git status: clean.

### Non-actions

- No proposal approval.
- No apply or undo.
- No Writer validation.
- No manuscript write, commit, push, purchase, or publication.
- No edits to REIN files (`frontend/src/pages/ReinPage.tsx`, `frontend/src/features/rein/*`, `backend/mission_control/api/rein.py`, REIN docs) or the Digital Intelligence repo.
- No edits to `config/sis_assistant_01.yaml`.

---

## 10. Checklist status

| Gate | Status | Basis |
|---|---|---|
| Extended editorial contract | PASS | 32 focused tests; live rubric in A/B/C |
| Browser-driven acceptance | PASS | Actual Mission Control UI, screenshots 01-05, proposal `rs-479d...` |
| Stephanie conversational acceptance | **NOT MET** | Live chats #30-#35. #32 retrieval-only succeeded; #33 repeated read after search; #34 avoided read but reused a call id; #35 avoided read and completed generation once, but exhausted the tool/continuation budget on extra searches before critique or recommendation. Messages 90/95 also failed `tool_call_id_invalid`; operator-shaped prompts and second conversation were required for the earlier successful path |
| Failed-turn side effect | **FIXED - TEST VERIFIED** | All tool-call IDs prevalidated before any tool executes; duplicate-ID retention test passes and registry is never called |
| Source integrity | PASS | Hash unchanged; all four proposals bound to `0652cd1f...` |
| Workflow execution | PASS | Real Worker calls; observed routes; no fallback in successful cases |
| Pending retention | PASS | Four pending proposals; no approval/apply/withdraw/reject |
| Restart recovery | PASS for existing result; new proposals not separately restart-tested | 19:08 restart and mid-task environment restart recovered the existing proposal and ledger |
| Editorial usefulness | PASS WITH LIMITATIONS | A `revise`, B `revise`, C `no_change`; A/B retained but not editorially endorsed |
| Budget compliance | PASS | Mission $0.0325311/$5, reserved $0.00; Stephanie chat $0.02837750 added (including all natural-language attempts), page $0.193643/$5 |
| Existing pending proposal preserved | PASS | `rs-20992e3440e34a85` still pending, source/replacement unchanged |
| No manuscript modification | PASS | SHA unchanged; no approval/apply/undo |
| Focused tests | PASS with one pre-existing unrelated failure | Mission 32, Stephanie tools 14, read-only/side-effect/manifest tests 4 + manifest regression 2; full worker_chat 27/28 (one pre-existing failure); frontend not rebuilt during correction |

---

## 11. Remaining limitations / blockers

1. **Stephanie tool-loop reliability.** The first real retrieval turn called `mission_read_current_chapter` twice with the same arguments and stopped on the repeated-tool guard. A later prompt that explicitly provided offsets and told her not to re-read still performed an extra search after generation. #33 repeated `mission_read_current_chapter`; #34 avoided read after the manifest fix but reused `resolve-distillation`; #35 avoided both, completed one generation, then spent the remaining tool budget on extra searches and hit the continuation limit before critique. The successful path required a single-tool prompt with exact JSON. The interface works, but the model's tool planning is not reliable without operator-shaped turns, so the conversational gate is **NOT MET**.
2. **Call-id failures and side effects.** Messages 90 and 95 both failed with `tool_call_id_invalid` and no assistant message. Message 90 executed critique `wrq_401d0a74...` (candidate `99723d49...`); message 95 executed retention and created duplicate `rs-e49a8f18f427485c`. The prevalidation fix prevents tool execution from an invalid/duplicate list, but it does not retroactively remove the duplicate. Attempt #34 is a new instance: the manifest change worked, but the model reused a call id across calls.
3. **Readback compactness.** `mission_get_review_studio_proposal` returned status and approval/application flags but omitted the source and replacement hashes. Mission's authoritative proposal endpoint and Review Studio readback provide those hashes; Stephanie's compact tool does not.
4. **Restart coverage.** The original pending proposal and ledger survived two restarts. The three created records (browser, failed-turn duplicate, clean retry) were not separately restart-tested. Their Workbench readback is verified; a further restart test would be required to claim restart coverage for them.
5. **Editorial quality.** A and B were not endorsed by the critic. They were retained as pending because the operator explicitly requested retention of the selected alternatives. A retained proposal is not an approved or applied edit, and the report does not present A/B as successful improvements.
6. **Undisclosed duplicate corrected.** `rs-e49a...` is now explicitly disclosed in every evidence surface. It remains pending and untouched, as instructed.
7. **Worker quota/invoice.** All costs are estimates from the Worker catalogue. Provider quota/invoice state remains unknown.
8. **Pre-existing test failure.** `test_worker_chat.py::test_large_tool_result_is_compacted_for_continuation_without_losing_current_request` fails on a stale tool-result-excerpt assertion. It was not caused by the AR-06-FINAL changes and was not fixed here.
9. **No L3/L4 or ecosystem-wide claim.** This is AR-06-FINAL execution evidence for the isolated Distillation workflow, not a claim of full AR-06 acceptance while the Stephanie conversational gate is NOT MET.

No approval, apply, undo, commit, push, purchase, publication, or manuscript modification was performed.
