# HARNESS-02A-R1 — Writer candidate handoff contract

**State:** deterministic adapter implemented; no cross-service write performed.  
**Date:** 2026-12-04.  
**Authority:** HARNESS-02A-R1 engineering; no HARNESS-02B or inference authorization.

## Owner boundary verified

Writer owns exact-source candidate validation and durable candidate receipts. Its existing contract is `writer.editorial-candidate-request/1`, implemented by `EditorialCandidateValidationService`, and its HTTP surface is:

- `POST /api/editorial-candidate-validations`
- `GET /api/editorial-candidate-validations/{receipt_id}`

The POST resolves the project from Writer's registry, resolves the chapter under the registered content directory, rechecks the exact normalized source text and raw source bytes, then persists an immutable receipt through Writer's existing receipt store. It returns `application_eligible: false`; it never applies a candidate. The GET rechecks receipt integrity, project/chapter ownership and current source freshness. This is the existing durable owner; Mission must not add another candidate ledger.

The `harness` Writer registration uses `C:\books\harness\content` as its content directory. Consequently, the Writer-relative path is `books/harness/<chapter>.md`, while Mission's ProjectRepository-relative binding is `content/books/harness/<chapter>.md`. The adapter uses the former only in the Writer request and keeps the separate canonical chapter ID for evidence correlation.

## Adapter behavior

`backend/mission_control/harness_cultivation.py::build_writer_candidate_request` accepts one response already normalized by the bounded Worker-response validator. It:

1. Rechecks the frozen full-file SHA-256 and derives the fixed excerpt by line binding.
2. Normalizes newlines exactly as Writer does and binds the whole-source fingerprint, Unicode-codepoint offsets and exact original text.
3. Rejects a candidate whose digest has changed or whose state is not `unaccepted`.
4. Carries the supplied Work Outcome envelope ID, Writer report/finding, source digest, Worker request ID and alternative ordinal into Writer's origin and evidence references. The adapter checks only ID syntax; it does not resolve or verify that envelope.
5. Emits only Writer's candidate-validation request. It cannot call Writer, dispatch Worker, persist a receipt, authorize acceptance or modify the manuscript.

Mission has a separate `resolve_active_cultivation_envelope` helper that reads the current objective and active envelope through the server-owned IntentService and EnvelopeService, checks exact programme/stage/objective/finding/policy bindings, then recomputes the commission digest from the fixed non-passage scope and recorded authorization reference. It is not wired to an HTTP orchestration route and always leaves dispatch unauthorized. The Mission suite `backend/tests/test_harness_book_purpose.py` passes 12 tests. This is contract evidence, not a live Writer HTTP round trip.

## Workbench boundary

Workbench's existing Chapter Improve service is not the same capability as Writer's editorial-candidate receipt. It is only mounted when both paired author authority and the PostgreSQL run store are available. The read-only configuration currently reports `enabled: false` because owner pairing is disabled. Pairing is deliberately not enabled or bypassed. No candidate has been sent to Writer and no candidate is available for Workbench review.

The remaining integration work includes authoritative Work Envelope verification and explicit HARNESS-02B binding before any dispatch, then connecting an authorized Worker result to Writer's durable receipt and exposing that receipt through Workbench's established author review path while preserving its pairing and acceptance controls. Any production connection, model inference, passage disclosure, candidate selection, service restart or canonical manuscript action remains governed by the existing separate gates.

## Evidence and limits

- Read-only source review: `C:\Projects\writer\packages\writer-runtime\writer_runtime\domains\validation\editorial_candidate.py`, `candidate_receipt_store.py`, and `C:\Projects\writer\packages\writer-web\writer_web\routes\editorial_candidates.py`.
- Read-only Workbench source review: `C:\Projects\workbench\src\workbench\chapter_improve\api.py`.
- No Writer or Workbench files were modified in this slice.
- No database migration, production endpoint, model route, service, manuscript or Git history was changed.
