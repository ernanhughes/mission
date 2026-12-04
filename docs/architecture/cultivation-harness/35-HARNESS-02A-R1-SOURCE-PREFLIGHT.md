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

## Current limitation

This preflight qualifies source identity and scope only. It is not the typed execution path, durable candidate lifecycle, or end-to-end integration required for R1 completion. Work Envelope registration, scoped Worker request/response, Writer candidate retention, Workbench handoff, evidence correlation, retained-learning retrieval, integration failure cases, and independent review remain outstanding. Preserve the separate operational gate and Workbench author-pairing boundary.
