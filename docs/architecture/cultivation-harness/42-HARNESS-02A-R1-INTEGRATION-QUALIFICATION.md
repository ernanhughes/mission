# HARNESS-02A-R1 — Cross-application integration qualification

**Date:** 2026-12-04  
**Disposition:** Priority 1 of document 41 passes for the bounded synthetic fixture. R1 remains open.

## Scope and evidence

The fixture exercises Mission's source-bound request builders and receipt matcher, Writer's actual editorial-candidate HTTP routes, `EditorialCandidateValidationService` and immutable SQLite receipt store, and Workbench's actual application, conversation, chapter parser, service-candidate admission route and durable file store. Each run creates a temporary book repository, temporary Writer project registry, temporary SQLite database and temporary Workbench home. A new Workbench app instance is created after admission to verify recovery from persistent state.

The Worker response is synthetic and passes through Mission's normal three-candidate response validator. Writer's deterministic validation engine response is also synthetic; Writer's candidate validation service, source checks, receipt construction, digest and persistence are real. No model provider, Worker service or production application was called.

The fixture covers LF and CRLF source bytes, a multi-line Unicode paragraph, a final newline, duplicate ambiguous paragraphs, exact Writer receipt retrieval/freshness, durable pending proposal recovery, source provenance and byte-for-byte unchanged source. Workbench rejects the duplicated paragraph as ambiguous. The successful cases retain a pending proposal after transient application state is discarded.

## Corrections found by the fixture

- Mission's receipt matcher expected unprefixed fingerprints, while Writer's receipt contract emits `sha256:<hex>`. Mission now verifies the Writer format for receipt, original-text and replacement-text fingerprints.
- Mission's Workbench handoff previously supplied a relative Writer chapter identifier. The handoff now resolves the source path under the registered Mission root and verifies the exact registered bytes.
- Writer normalizes newline forms for its span identity, while Workbench's local parser preserves CRLF inside a multi-line paragraph. Mission now sends Workbench the exact raw paragraph text and verifies that its newline-normalized form equals the Writer-validated span. Workbench checks the paragraph identity against that exact text. This preserves owner-specific text representations while keeping the same source passage bound.
- Both adapters now exclude the paragraph's final line terminator from editable paragraph text, matching Workbench's paragraph representation while retaining the final newline in the source file.

## Verification

The focused, explicitly long qualification run used Workbench's Python environment so the real Workbench and Writer packages could be imported together. It ran the cross-application fixture, Mission lifecycle tests and Workbench candidate-admission tests: **29 passed in 15.46 seconds**. The interpreter reported a Starlette/httpx deprecation warning and Mission's uninstalled pytest timeout option; neither affected the results. No broader suite was run.

The test is `backend/tests/test_harness_cross_application_integration.py`, marked `long`. The related Mission source is in `backend/mission_control/harness_cultivation.py`; the CRLF paragraph identity correction is in Workbench `src/workbench/review_studio_candidates.py`.

## Limits and next work

This qualifies deterministic owner-to-owner compatibility and persistence, not a live Worker execution, real Writer editorial validation, independent semantic evaluation, production authorization/reservation, or production service deployment. It does not clear the Workbench pairing/acceptance boundary or authorize HARNESS-02B. Priority 2 in document 41—Worker result retention/recovery or an explicit unresolved terminal state—remains the next implementation item. Evaluator lifecycle integration, production authorization/reservation provisioning, outcome-learning persistence and final independent review also remain open.

No canonical corpus file, production database or service was changed. No inference, passage disclosure, production write/restart, commit or push occurred. Existing dirty worktrees were preserved.
