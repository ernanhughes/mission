# AR-04A — Acceptance assessment

**Verdict: PARTIAL IMPLEMENTATION; AR-04A NOT ACCEPTED.**

## AR-04A-R1 addendum — live qualification status

On 2026-12-01 (client date), the live Distillation chapter read and exact paragraph selection were verified in the Mission Control browser after restarting the backend to load the `markdown_sha256` response fix. The chapter's raw-file hash matched the registered live file. The source mode was restored to pinned after qualification. The original pinned mode was `a632c716-f82b-42a0-85eb-e275caea0e96`; ALIVE restored pinned mode with a new capture `bcc4dbc7-092e-49ef-869a-0706de9d78a6`, so the prior capture identifier itself was not restored.

AR-04A-R1 remains **BLOCKED / NOT ACCEPTED**. The browser slice stopped before inference because the configured Workbench is the pre-existing listener on port 7420, which does not expose the AR-04A candidate admission route. No isolated Writer registration, Worker candidate generation, critique, durable proposal, Writer validation, independent review, or durable screenshot was completed. See the AR-04A-R1 records for exact evidence and the updated handoff. No canonical manuscript bytes changed.

The gate has a concrete authority decision, a bounded ALIVE source contract, and a durable Workbench proposal admission path integrated behind Mission Control. The proposal path is fail-closed and cannot be edited or applied before AR-04B. Canonical manuscript mutation was not performed.

## Verified

- Mission Control has explicit live/current versus pinned/historical source controls and calls the existing registered ALIVE APIs.
- Worker generation and critique records are bound to source, selection, instruction, candidate revision and request IDs before proposal admission.
- Workbench independently checks exact current paragraph identity and persists an idempotent pending Proposal with project/book/source/repository and model provenance.
- Historical-mode, changed-source, changed-selection, malformed identity, repeated paragraph and conflicting idempotency cases are refused in focused tests.
- Review Studio candidate edit and accept operations remain blocked pending AR-04B.
- No canonical source file was changed.

## Focused verification

| Component | Command/scope | Result |
| --- | --- | --- |
| Mission backend | `backend/tests/test_editorial_ai.py` (marked long; directly relevant to source, protected text, proposal forwarding and budget gates) | 7 passed in 3.15 s |
| Mission ALIVE mode route | `backend/tests/test_living_book.py -k source_mode_live_switch` | 1 passed in 1.34 s |
| Mission frontend | `src/test/EditorialWorkbench.test.tsx src/test/ReviewStudioPage.test.tsx` (marked long; directly relevant to response isolation and editorial controls) | 14 passed in 3.93 s |
| Workbench | `tests/test_review_studio_candidate_admission.py` | 8 passed in 6.97 s |
| Frontend production build | `npm run build` | Passed; Vite reported existing large-chunk advisory |
| Whitespace | `git diff --check` in Mission | Passed |

The first Workbench run found a test failure in Git revision lookup because it used the Markdown file as the Git working directory. The code now uses the chapter's parent directory; the complete focused suite was rerun and passed. The first ALIVE mode test found that Mission read `binding_ref` from the ALIVE book listing rather than its detail response. The service now fetches the registered book detail before switching; the targeted test passes. Python runs emitted the existing Starlette/httpx deprecation warning.

## Remaining AR-04A conditions

1. Switch the selected registered ALIVE source to live mode through the visible UI and verify a current manuscript read without writing it. The observed Distillation source was pinned; no live-source switch was made in this gate.
2. Demonstrate one complete real Mission → Worker → Workbench durable-proposal flow against a named isolated current-source copy. This gate's Workbench tests used isolated fixtures; no model calls or live end-to-end proposal were made.
3. Resolve Writer's validation/approval contract with Workbench's existing mutation executor and authenticate the approving operator for isolated work.
4. Close or explicitly gate the remaining AR-03 reliability cases: browser download verification, repeated-text export ambiguity, out-of-order and selection/capture changes during Worker work, protected-content coverage in the applicable path, and unsaved-navigation handling. Existing delayed-generation and browser-storage failure tests do not cover every case.
5. Capture durable screenshots during the live isolated qualification.

Because current-source runtime access and end-to-end durable proposal admission have not been demonstrated, AR-04A does not pass its acceptance gate yet. AR-04B implementation and application remain unauthorized until those conditions are closed and AR-04A is accepted. AR-04C remains separately gated by exact proposal approval.

## Repository state

Mission base revision: `90295020a30dfa886229c03b03486b4d0e1cc9a7`.

Workbench AR-04A base revision: `f2710bd0cb63583bbe0bd1a0a6b5f640d0760f60`; isolated branch `codex/ar04a-review-studio-candidates`.

No merge, push or destructive Git operation was performed. Pre-existing unrelated working-tree modifications were preserved. Long tests were run only where the AR-04 acceptance commission directly made their source-safety and asynchronous behavior relevant; unrelated full suites were skipped.

## AR-04A-R2 status

**Partial qualification; AR-04A not accepted.** The deployment blocker and isolated pending-proposal workflow passed. Writer semantic/finding-specific qualification, operator identity, independent engineering review, material reliability/export/parser cases, and durable R2 screenshot evidence remain open. AR-04B stays on HOLD. See `AR-04A-R2-ACCEPTANCE.md`.

## AR-04A-R3 — final safety gate (2026-12-02)

**Status: CONDITIONAL QUALIFICATION; AR-04A remains NOT ACCEPTED for AR-04B application.** R3 closes the Workbench current-source ALIVE digest check and UI retention of a late critique for a different candidate. Focused frontend tests pass 16/16 and focused Workbench admission/proposal tests pass 17/17. The retained proposal stays pending and no source was changed.

Open acceptance gates are verified isolated operator identity and scoped authorization; implementation/qualification of an exact proposal-bound approval consumer; an independently verifiable Writer receipt consumed by Workbench; the remaining material async/navigation/export-parser matrix; and an independent engineering review. Worker was unavailable on 7317 and its supported Worker-only launch was rejected by execution policy, so no R3 review inference or spend occurred. The controlled restart attempt was also blocked by policy; persisted state recovered across an observed process gap. See `AR-04A-R3-ACCEPTANCE.md` for gate decisions and test evidence. AR-04B and AR-04C remain on HOLD.

## AR-04-FINAL superseding completion record — 2026-12-02

The owner commissioned AR-04-FINAL to complete implementation and test the governed isolated application workflow. The new implementation adds Writer receipt consumption, exact approval, Workbench apply/undo, Mission routes, and durable proposal-state rehydration. Workbench focused application/admission tests pass 19/19; Review Studio focused frontend tests pass 16/16 and the production build passes. See `AR-04-FINAL-IMPLEMENTATION.md`, `AR-04-FINAL-TEST-RESULTS.md`, and `AR-04-FINAL-ACCEPTANCE.md`.

This does not retroactively change the historical R3 record. The current operational verdict is **implementation conditionally accepted; live isolated application not verified**: the active Workbench listeners lack the new routes, and Mission Control cannot stop an unmanaged listener. The independent Worker review and follow-up are recorded in `AR-04-FINAL-INDEPENDENT-REVIEW.md`; the P1 local-authority limitation still blocks a live-use acceptance claim. The registered canonical and isolated chapter hashes remain unchanged. AR-05 remains on hold pending live route deployment and isolated application evidence.
