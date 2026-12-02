# AR-04A — Proposal and approval contract

## Durable proposal

Mission Control verifies the current ALIVE source and the settled Worker generation and critique records before forwarding a candidate. Workbench then independently rebinds the exact original to one current editable paragraph and stores an ordinary durable Workbench Proposal in conversation state. The record carries a schema version, project and ALIVE book IDs, canonical path, ALIVE capture and body digest, Workbench raw and normalized source digests, paragraph identity, repository revision when available, original and replacement text/digests, instruction digest, generation and critique request/model/candidate identities, and idempotency identity.

Retries with the same idempotency key and payload return the same Proposal. Reusing the key with a changed payload fails. Admission does not write manuscript bytes. Focused Workbench tests exercise persistence across reload, exact mapping, repeated-text refusal, source mismatch, idempotency, and the pre-AR-04B edit/apply block.

## State and approval

An admitted candidate is `pending`; a browser session is not an approval record. Review Studio keeps the retained Workbench Proposal ID visible and does not expose an apply action. Workbench currently has proposal application mechanisms, but the inspected path lacks authenticated human actor identity and an exact-replacement approval record that Writer validates immediately before execution. Consequently this contract does not claim that a pending Proposal has been approved or is applicable.

AR-04B must add/reuse an explicit approval record bound to Proposal ID, current source identity, original digest, exact replacement digest, validation result, actor identity and idempotency key. The authoritative Writer gate must reject stale or unapproved records and delegate a single operation to Workbench's existing transaction mechanism. The successful receipt must bind the read-back bytes to the same approval. No Mission or browser code may write manuscript files.

## Cost and model provenance

All generation and critique calls remain Worker-only. Mission checks its persisted $5.00 cumulative investigation budget before reserving a request and records Worker request IDs, model identity and allowance-equivalent estimate. Those estimates are not provider invoices. No model call was made for this AR-04A implementation or its tests; incremental recorded inference spend is `$0.00`. The prior AR-03 report records a cumulative estimate of `$0.0199051` against this investigation's `$5.00` ceiling; billing remains unknown.
