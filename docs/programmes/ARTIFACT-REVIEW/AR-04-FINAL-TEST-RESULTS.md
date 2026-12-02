# AR-04-FINAL — Test results

## Focused suites

| Area | Scope | Result |
|---|---|---|
| Workbench application and candidate admission + adjacent proposal checks | Long, directly targeted `tests/test_review_studio_candidate_admission.py`, `tests/test_review_studio_application.py`, `tests/test_proposals_checks.py` in `C:\Projects\workbench` | 22 passed; 1 existing `PytestRemovedIn10Warning` |
| Mission frontend | `src/test/EditorialWorkbench.test.tsx`, `src/test/ReviewStudioPage.test.tsx` | 16 passed |
| Mission frontend build | `npm run build` | Passed; Vite reported existing large-chunk advisory |
| Mission backend | `backend/tests/test_editorial_ai.py` | Not verified: the repository's `aitest` runner exited 1 without emitting a test report. Repeating through `python -m pytest` produced the same runner response. |

Workbench tests cover same-origin refusal, Writer receipt digest verification/tampering, exact approval and renewal, stale-source refusal, apply, duplicate apply idempotency, undo, and rehydrated proposal state. The apply/undo tests use a temporary Git fixture; they are not evidence of mutation to the registered on-disk qualification chapter.

The delayed-response frontend cases remain included in the focused frontend files. Long corpus suites and unrelated full suites were skipped. No Writer `long` corpus was run.

## Live route check

Mission `8790` and Worker `7317` were available. Workbench `7420` returned no `/api/*/review-studio` routes; qualification listener `7426` exposed only `/api/review-studio/candidates`. Consequently the new Mission-to-Workbench application flow could not be exercised end-to-end in the running deployment.
