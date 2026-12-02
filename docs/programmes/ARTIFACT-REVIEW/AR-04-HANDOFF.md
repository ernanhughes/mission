# AR-04 — Governed editorial approval and application

AR-03 has a conditional pass for the read-only editorial workflow. The owner has authorized AR-04A focused implementation and read-only source work. AR-04A is **in progress and not yet accepted**; see `AR-04A-ACCEPTANCE.md`. AR-04B remains gated on AR-04A acceptance and is limited to disposable isolated copies. AR-04C canonical mutation remains separately gated by approval of one exact proposal.

## Proposed approval and apply path

Use Mission Control Review Studio as the proposal presentation and human approval surface. The actual existing mutation executor is Workbench; Writer is the validation and policy gate for the future governed path. A single Writer-authorized operation may delegate to Workbench's existing transaction and receipt mechanism. Do not add a competing apply engine in Mission Control or route around the Writer gate. The actual local operator identity is not yet authenticated, so any AR-04B operation must be restricted to a named isolated source until identity is resolved.

The apply operation must require an explicit human approval bound to an immutable proposal receipt containing project/book identity, canonical path, current source/capture digest, exact paragraph mapping and span, original text digest, approved replacement digest, model/human provenance, and a unique idempotency key. Re-read and verify current source immediately before write. Reject historical captures, stale source hashes, ambiguous/repeated paragraph matches, changed mapping, unsupported protected content, unauthorized identity, and replay with conflicting payload. Never silently relocate a match.

Writer must validate the proposal and perform the only canonical mutation. Persist an application receipt with before/after hashes, actor, approval, validation results, timestamp, idempotency key and Writer result. Read the file back and verify the expected change. On failure, return a recoverable status with a documented rollback/recovery path; do not report success until read-back passes. Mission Control must reconcile its proposal state from the durable Writer receipt and display applied, rejected, stale, failed or recovery-required states distinctly.

## Gate before AR-04B implementation

1. AR-04A is accepted with current-source runtime access and end-to-end durable proposal evidence.
2. Writer validation and Workbench execution contracts are composed behind one operation; operator authority is authenticated or constrained to the named isolated source.
3. Focused acceptance plan covers current and historical captures, repeated text, stale writes between review and apply, simultaneous attempts, idempotent retry, authorization failure, process interruption, rollback and verified read-back.
4. No automatic publication, background apply, provider-triggered write or unreviewed mutation.

AR-03 limitations (browser-session storage, missing durable screenshot package, actual browser download not captured, incomplete async matrix, unknown invoice amount, and cost history truncation) remain documented in `AR-03-R2-CLOSURE.md` and are carried into `AR-04A-ACCEPTANCE.md`. They do not authorize bypassing the AR-04B gate.
