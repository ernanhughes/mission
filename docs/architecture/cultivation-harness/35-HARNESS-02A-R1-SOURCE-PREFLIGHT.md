# HARNESS-02A-R1 — source-bound cultivation preflight

**State:** implemented and deterministically verified; read-only preflight only.  
**Authorization:** HARNESS-02A-R1 engineering. This endpoint does not authorize or perform HARNESS-02B, Worker dispatch, model inference, or manuscript mutation.

## Contract

`POST /api/harness/cultivation/preflight` accepts only a fixed shortlist `candidate_id` and a `purpose_revision`. The request schema forbids extra fields. The server:

1. Resolves exact Mission project ID `harness` and requires its registered project kind to be `book`.
2. Checks the candidate ID against the fixed, source-bound shortlist and the owner-confirmed purpose revision.
3. Resolves source roots only from the registered Book and ProjectRepository records.
4. Uses the fixed relative source path from the candidate binding, rejects traversal/escape and ambiguous source roots, and compares current bytes with the frozen source SHA-256.
5. Returns the exact chapter, Writer report/finding identities, objective and purpose-derived rubric, without returning manuscript passage text or an absolute filesystem path.
6. Always returns `dispatch_authorized: false`, `dispatch_started: false`, and blocker `HARNESS_02B_REQUIRED`.

Unknown candidate, stale purpose, missing or ambiguous project/source identity, or changed source bytes fail closed before any external request. The endpoint does not register a Work Envelope, call Worker, mutate Writer/Workbench, or write a candidate.

## Deterministic evidence

`backend/tests/test_harness_book_purpose.py` covers exact project identity collisions, purpose/objective/effect binding, frozen source digest match, missing/ambiguous/unknown sources, stale source rejection, and the API response's non-dispatch/no-passage properties. The test substitutes temporary registered roots and makes no live service or model calls.

A read-only Mission registry check confirmed the exact project ID and repository path (`C:\books\harness`) and the registered chapter directory. The source verifier was then run against those registered roots; all three shortlisted source digests matched their frozen values. The checks read hashes only, returned no passage content, and did not restart or deploy Mission.

## Typed Worker payload preparation

`backend/mission_control/harness_cultivation.py` builds a strict `worker.work-request.v1` payload from raw verified source bytes, the fixed candidate line range, one fixed candidate ID, the confirmed purpose revision, and opaque authorization/episode/submission/correlation identities. It derives the excerpt from the source bytes rather than accepting caller text or offsets. The payload binds the Writer report/finding, source and selection digests, objective, rubric, candidate-only effect, private data policy, `default_deepseek_go` route, `default` policy, one-call declaration, 90-second timeout and 1,200-token output limit for three alternatives and rationales. A UTF-8-bytes/4 input-size estimate must fit the 1,200-token allowance estimate.

The builder has no network or persistence operation. It validates the syntax of an authorization reference but does not establish that it names an active Work Envelope or independently approved HARNESS-02B decision. Its output explicitly records `dispatch_authorized: false`; metadata claims about attempts/fallback are descriptive and are not Worker-enforced controls. A deterministic response validator requires exactly three distinct candidates, retains output digests and rejects changes to protected technical content. A separate `resolve_active_cultivation_envelope` helper obtains the current objective from Mission's server-owned IntentService and the active envelope from its EnvelopeService, checks fixed programme/stage/objective/finding/policy bindings, and recomputes the commission digest over the exact candidate scope and recorded authorization reference. It returns `dispatch_authorized: false`; no route currently invokes this helper, and it does not qualify current Worker admission or create an investigation reservation.

Mission also has a deterministic adapter from one validated alternative to Writer's `writer.editorial-candidate-request/1` contract. It binds the exact excerpt and normalized whole-source fingerprint, uses the Writer-registered relative path (`books/harness/<chapter>.md`), and carries the supplied Work Outcome envelope ID plus finding/report, Worker request and alternative identity references. It checks the envelope ID's syntax but does not resolve or verify that the envelope. It makes no HTTP call. Writer exposes `POST /api/editorial-candidate-validations` and `GET /api/editorial-candidate-validations/{receipt_id}`; its immutable receipt is durable in Writer's own store. The endpoint re-resolves the registered chapter and exact source before persistence, and the receipt does not authorize applying a change. The adapter is covered by deterministic boundary tests; a cross-service HTTP round trip has not been run.

Workbench's Chapter Improve interface is a separate workflow. Its service is mounted only when paired author authority and a PostgreSQL run store are available. The current read-only configuration reports the author-pairing blocker. No route, pairing state or acceptance boundary was changed. Worker dispatch, an actual execution's Writer receipt, Workbench candidate presentation, evidence correlation, learning retrieval, end-to-end failure recovery and independent review remain outstanding.

## Current limitation

This slice qualifies source identity/scope and prepares typed Worker and Writer contracts, but it does not execute the full path or retain a candidate. Verified Work Envelope authorization, scoped Worker dispatch/response validation, Workbench candidate presentation, evidence correlation, retained-learning retrieval, end-to-end integration failure cases, and independent review remain outstanding. Preserve the separate operational gate and Workbench author-pairing boundary.
