# AR-00 Persistence and authority

Mission Control's PostgreSQL DB is its operational store; it also has source-specific local projections and event/workflow records. Writer owns its ignored `.writer/editing` reports. ALIVE owns approved source custody, captures, sessions and reading/workspace state. Workbench's described ledger and Git commit own its paragraph decision/apply trail. Improve has separate persistence and apply/recovery modules. These ownership statements are based on inspected docs/source slices; schemas and deployed state were not inspected.

Keep canonical content in the source application/repository. Keep Writer reports with Writer. Keep proposal, decision, apply and undo with the chosen authoritative change owner. MC may retain source IDs, external operation IDs, queue projection freshness and UI navigation/session pointers only where an existing contract supports them. Do not copy a second manuscript, mirror approval rows as authority, or make ZeroMQ the ledger.

Mutation command must bind artifact ID, expected base revision/hash, exact target ID and original hash, replacement digest, proposal/provenance, validation evidence, explicit actor/decision and idempotency key. Owner rechecks all bindings atomically immediately before apply; stale or ambiguous targets fail closed. Read back the committed revision and retain owner receipt. Unknown timeout outcome is reconciled before retry. Undo uses owner-supported revert, never silent overwrite.

Open issue: whether Workbench, Writer `apply`, Improve, or ALIVE owns the specific real book chapter mutation intended by the milestone. No apply integration until this is resolved from executable contracts and ownership docs.
