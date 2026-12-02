# AR-04A-R2 — Acceptance assessment

**Verdict: PARTIAL QUALIFICATION; runtime capability and pending-proposal workflow demonstrated; exact running build identity and final acceptance gates remain open. AR-04A NOT ACCEPTED. AR-04B remains HOLD.**

| Gate | Verdict | Basis |
| --- | --- | --- |
| A. Intended Workbench runtime | Partial | PID 48052 on 7426 accepted candidate admission and returned the proposal; GET to the route returned 405 as expected. No runtime build fingerprint proves the process revision/checkout. Existing 7420 process remained untouched. |
| B. Mission-to-Workbench compatibility | Pass for this run | Mission routed to 7426 through supported restart configuration and completed candidate admission; it was restored to 7420 afterward. Automated capability/version diagnostics are not implemented. |
| C. Isolated manuscript registration | Pass | Named ALIVE/Writer isolated book and source root; distinct from canonical root. |
| D. Live source reading | Pass | Mission UI showed live/current isolated chapter and exact source identity. |
| E. Worker generation and critique | Pass | Two recorded Worker requests, separate models and request IDs; critique accepted. |
| F. Durable proposal admission | Pass | Workbench proposal `rs-90220e2783264259` retained as pending. |
| G. Reload and immutability | Pass, API-level | Conversation GET returned the same proposal and hashes; source remained unchanged. Process-restart durability and duplicate/stale adversarial cases were not rerun here. |
| H. Source and candidate identity | Pass | Raw source, original selection and replacement digests are recorded and match the durable proposal. |
| I. Writer validation | Partial | Exact proposal-bound deterministic verification ran; semantic finding-specific evaluation is unknown and CLI regression evidence is limited. |
| J. Operator authority | Unresolved | No authenticated human principal was demonstrated. A pending proposal is not an approval. |
| K. Material reliability verification | Partial / open | This run does not close the AR-03 race, malformed-response, storage/navigation, ambiguity or actual-download/parser matrix. |
| L. Independent engineering review | Not performed | No supported generic Worker code-review endpoint was identified; editorial critique is not a substitute. The software-quality second-review path requires a completed evidence-backed evaluation and is not a free-form patch review. |
| M. Source mutation protection | Pass for this run | Before/after isolated and canonical hashes match; proposal remains pending; no application occurred. |
| N. Durable evidence | Partial | Source/candidate identities and Writer JSON results retained. Actual R2 browser screenshot and browser export file are absent. |

## Test evidence

Focused checks previously run for this qualification: `backend/tests/test_editorial_ai.py -k worker_call_result` (1 passed, 7 deselected, 1.22 seconds); `backend/tests/test_living_book.py -k review_artifacts` (1 passed); Review Studio ALIVE registration frontend test (1 passed, 11 skipped); frontend build succeeded. The long capability-resolution corpus and broad suites were deliberately not run, consistent with `AGENTS.md`; they are not routine stage smokes. No additional tests were run in this documentation closeout.

## Decision and next gate

AR-04A-R2 closes the specific deployment mismatch and demonstrates the isolated live source → Worker alternatives → separate critique → durable pending Workbench proposal → API reload → non-mutating Writer verification workflow. It does not satisfy all acceptance conditions. Close verified operator identity, independent Worker engineering review, AR-03 reliability/export/parser cases, and durable browser evidence before changing the verdict. Keep AR-04B and all application actions on hold. The next step is a bounded corrective qualification of those remaining gates, not another runtime deployment investigation.

