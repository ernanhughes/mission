# CULTIVATION-HARNESS-02A — Implementation review

**Verdict: PARTIAL ACCEPTANCE. The project-understanding foundation is implemented, but the operational harness is not yet ready.**

## Source-level review findings

The supplied source reveals several important issues that should be addressed before operational qualification.

| ID | Finding | Priority |
|---|---|---|
| CH02-F01 | The Harness book has no authoritative purpose contract | Required |
| CH02-F02 | Existing execution requests cannot carry chapter context | Required |
| CH02-F03 | Worker output may disappear after a service restart | Required |
| CH02-F04 | Candidate-only policy does not yet provide candidate isolation | Required |
| CH02-F05 | The frontend treats every HTTP 409 response as an ambiguous submission | Correct |
| CH02-F06 | Project understanding currently influences access restrictions, but not intellectual work | Required demonstration |
| CH02-F07 | Project identity relies partly on repository basename matching | Investigate collisions before expanding |
| CH02-F08 | Independent source-level review remains incomplete | Required |

### F01 — The book needs to understand its purpose

The implementation correctly refuses to treat a software charter as a source of book-specific intent. [Original supplied backend source: lines 125–165.]

We now need an appropriate book-purpose contract.

However, this should not be something invented by an AI inspecting the manuscript. We should establish the purpose explicitly and allow the author to confirm it.

### F02 — We need an actual execution path

The existing Worker launch path was designed for H6. It resolves a Work Outcome objective, restricts execution to free local-only routes and sends the objective to Worker. [Original supplied backend source: lines 383–420 and 439–448.]

That is useful existing infrastructure, but it does not yet provide the context required for cultivating a book.

I would retain the existing H6 path unchanged and introduce a narrowly scoped cultivation capability using the existing Worker infrastructure.

Do not simply remove the local-only restriction from the generic launcher.

### F03 — Durable knowledge and artifacts

This is particularly important for the wider programme.

The current artifact endpoint explicitly states that raw Worker results are retained in process memory and may become unavailable after a restart. [Original supplied backend source: lines 356–372.]

A cultivation harness cannot reliably accumulate knowledge if the underlying results disappear.

We need to establish durable ownership of:

- The proposed change.
- The source revision and evidence.
- The evaluation.
- The execution identity.
- The resulting learning record.

Writer may already provide suitable persistence for editorial candidates. We should investigate and reuse that before introducing another storage mechanism.

### F05 — An avoidable operational problem

The frontend currently treats every HTTP 409 response as an ambiguous submission outcome. [Original supplied frontend source: lines 123–142.]

However, the backend deliberately returns HTTP 409 with `HARNESS_02B_REQUIRED` before accessing Worker or registering an execution envelope. [Original supplied backend source: lines 389–400.]

These are different situations:

| Response | Meaning |
|---|---|
| `HARNESS_02B_REQUIRED` | Execution was not dispatched |
| `DUPLICATE_SUBMISSION` | Existing submission requires inspection |
| `WORKER_OUTCOME_UNKNOWN` | Execution may have occurred |
| Other transport failure | Requires reconciliation |

The frontend should distinguish these rather than locking the operator into an unnecessary unknown-outcome state.

## Recovery provenance

Recovered from the ChatGPT HARNESS-02A implementation review in the Digital Intelligence project conversation, 2026-12-04. The finding table and detailed F01, F02, F03 and F05 explanations retain the original wording, with conversation-only file citations converted to portable source-line references. F04, F06, F07 and F08 were listed in the original table without separate detailed finding subsections; their requirements are addressed in the recovered R1 commission. No additional finding text or severity has been invented.

Original backend: `backend/mission_control/api/harness.py` (475-line supplied snapshot). Original frontend: `frontend/src/features/harness/HarnessPage.tsx` (237-line supplied snapshot). Line numbers refer to those snapshots, not necessarily the current checkout.

Original review limitation: My review is grounded in the supplied implementation report and the two application source files. I have not independently inspected Worker, Writer or Workbench internals, the 65 editorial signals or the live runtime. Consequently, the recommended reuse paths still require verification. The proposed book purpose also requires your confirmation before it becomes authoritative.
