# AR-03-R2 — Operational UI qualification and closure

Date: 2026-12-01  
Verdict: **CONDITIONAL PASS — read-only editorial workflow**  
Baseline: `90295020a30dfa886229c03b03486b4d0e1cc9a7`; changes remain uncommitted. Unrelated existing worktree changes are preserved.

## Scope and implementation

The manual workbench was already present. AR-03-R1 added Worker generation and critique. AR-03-R2 corrected source digest verification, protected-token order/multiplicity checks, malformed Worker envelope handling, critique-to-revision binding, in-flight input locking, exact Writer-to-ALIVE path resolution, and export object-URL lifetime. No canonical source write occurred and no apply pathway was added.

Changed implementation/test paths include `backend/mission_control/editorial_ai.py`, `backend/mission_control/api/editorial_ai.py`, `backend/mission_control/main.py`, `backend/tests/test_editorial_ai.py`, `frontend/src/api/client.ts`, `frontend/src/app/App.tsx`, `frontend/src/components/CommandPalette.tsx`, `frontend/src/components/Layout.tsx`, `frontend/src/features/review-studio/`, `frontend/src/pages/ReviewStudioPage.tsx`, `frontend/src/styles.css`, and focused tests for Review Studio, source selection, Living Book and Writer. The repository has additional pre-existing dirty changes; this list is not a claim that every modified path originated in AR-03.

## Live UI execution

Mission Control `http://127.0.0.1:8790` used ALIVE project `distillation`, chapter `02-chapter.md`, capture `a632c716-f82b-42a0-85eb-e275caea0e96`. Complete file SHA-256 `def4439520627412cff22f69223e30867f502012ccf625dd741aa6a3eb8b79fa`; selected source SHA-256 `cbaf7edd42af83d516500163c80e95fe6574f252aa4cca86440ef219fa2349b4`; span `[0,367)` Unicode codepoints. Generation via the UI returned three alternatives, Worker request `wrq_704e341eba45dce68c63916b3f940f6a`, DeepSeek V4.1 Flash, 18,365 ms, high estimate `$0.001379`. Critique via UI returned ACCEPT advisory with meaning/protected flags true and no issues, Worker request `wrq_dceed5102afa9fe256154388ce539c40`, GPT-6 Luna, 4,088 ms, high estimate `$0.000259`.

The manually refined revision was: “A word that describes every improvement describes none. A model is called ‘distilled’ when it is smaller, trained on another model’s outputs or synthetic data, quantised, merged with another checkpoint, or given a memory of tool calls. Each operation can be useful; they still differ, and a single label hides the questions that determine whether they worked.” Navigation to chapter 03 and back restored revision, all three candidates, selected Alternative 1, critique and operation in browser-session storage. Source remained unchanged. Export click did not yield a verifiable downloaded file. No durable screenshots were saved; screenshot requirement remains open.

## Verification

- Frontend focused suites: `npx vitest run src/test/EditorialWorkbench.test.tsx src/test/ReviewStudioPage.test.tsx src/test/BookMarkdownSourceSelection.test.tsx` — 17 passed (3.36 s).
- Backend focused suite: `python -m pytest tests/test_editorial_ai.py -q` — 6 passed (3.7 s); acceptance-directed run despite the repository long-test convention.
- Writer focused parser/preview tests using `C:\Projects\writer\venv\Scripts\python.exe` — 2 passed (0.78 s).
- Isolated Writer consumer check: export parsed as one block; preview accepted one, rejected zero; temporary target unchanged. This used the current export template, not an actual downloaded browser file.
- `npm run build` passed; existing large-chunk warning.
- `git diff --check` passed; only line-ending conversion warnings were reported.
- Long/unrelated suites were not run. Living Book tests were not rerun in this closure loop; renderer behavior was not changed by the latest fixes. Writer capability-resolution corpus (~2 min), broad frontend/backend suites, full async fault matrix and app/browser restart tests are deliberately deferred/open.

## Cost and data handling

AGENTS.md sets a cumulative **$5.00 per-investigation** hard ceiling covering retries and reviewers. The UI showed `$0.0069` estimated at capture. Independent Worker engineering review adds a separate high allowance-equivalent estimate `$0.0130051` (low `$0.0079678`), not included in that UI ledger; conservative known cumulative estimate is approximately `$0.0199051`, far below the ceiling. These are estimates, not invoices. Actual billing/quota remains unknown. No direct provider calls or local Ollama inference were used. Book-passage use was within prior user authorization; private Worker routing is not local inference.

## Acceptance matrix

| Criterion | Verdict | Evidence / limit |
|---|---|---|
| A. Mission Control browser workflow | Conditional pass | Live generation, critique, manual refinement, and session restoration; no durable screenshots or verified browser download. |
| B. Worker alternatives | Pass | Three genuine UI candidates from Worker. |
| C. Independent model criticism | Pass for execution | Separate GPT-6 Luna critique; editorial decision is advisory. |
| D. Source/candidate identity | Conditional pass | Full source and selected-span digests, capture and span; no exhaustive historical/concurrency matrix. |
| E. Protected content | Conditional pass | Ordered token preservation tests; not a complete semantic or exhaustive syntax guard. |
| F. Draft handling | Conditional pass | Restores within browser-session storage; no durable restart guarantee, explicit quota-error proof or navigation-loss warning. |
| G. Writer export | Conditional pass | Real Writer parser/preview on isolated content; actual downloaded file and repeated-text edge cases not verified. |
| H. Async reliability | Conditional pass | Stale generation and input locking addressed; broad timeout, duplicate, malformed and out-of-order matrix remains open. |
| I. Cost accounting | Conditional pass | Estimates reconcile under $5, but review estimate is outside app ledger and invoice unknown. |
| J. Engineering review | Conditional pass | Genuine Worker review; seven P2 remediations, P3 200-entry history truncation remains; gaps documented. |
| K. Canonical mutation protection | Pass | No canonical write occurred; application path remains unavailable. |
| L. Durable evidence | Open | Request IDs and hashes retained; required screenshots were not saved durably. |

## AR-04 boundary

AR-03-R2 authorizes the sequential AR-04 commission. AR-04A focused implementation and read-only source work are underway; this does not authorize canonical writes. AR-04A's current partial verdict and remaining entry conditions are recorded in `AR-04A-ACCEPTANCE.md`. AR-04B remains gated on AR-04A acceptance and isolated-source qualification; AR-04C requires separate approval of one exact canonical proposal.
