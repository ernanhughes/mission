# AR-05 — Focused test results

## Ran

- `backend/tests/test_editorial_ai_routing.py`: **2 passed** (0.03 seconds). Covers the Workbench proposal-state resource URL and post-mutation ALIVE refresh/read-back behavior.
- Workbench `tests/test_review_studio_application.py` and `tests/test_review_studio_candidate_admission.py`: **14 passed** (9.80 seconds). These are marked `long` and were run because the commission requires the live application acceptance gate.
- Writer `tests/runtime/test_editorial_candidate_validation.py`: **5 passed** (1.29 seconds).
- ALIVE `tests/test_live_sources.py` and `tests/test_living_book.py`: **11 passed** (31.95 seconds) as release-gate checks. Both modules were marked `long` after observing their runtime so ordinary loops exclude them.
- Ruff on the changed Mission implementation and test files: **passed**.

The repository's configured `aitest` wrapper reported 0 discovered/selected tests and `INFRASTRUCTURE_FAILURE` for the first invocation. Running the focused file directly with pytest (`-o addopts=''`) collected and passed both tests. That direct invocation emits existing pytest warnings for unregistered `aitest_*` configuration options and a Starlette/httpx deprecation.

## Deferred

- Mission `test_editorial_ai.py` is marked `long` and was deliberately skipped under Mission guidance.
- Full backend/frontend suites were not run.
- The live Writer validation, scoped approval, isolated apply/read-back, duplicate apply, undo and duplicate undo passed. Mission restart while pending and ALIVE restart after the source events passed. External ZeroMQ delivery, out-of-order event handling, Workbench restart while applied, missed-notification recovery and independent Worker review remain unverified.
