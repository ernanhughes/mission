# AR-05 — Handoff

**Status: HOLD until AR-04 live deployment and isolated application evidence is complete.**

AR-05 scope remains ALIVE and ZeroMQ synchronization: define event identity and delivery guarantees, reconcile duplicate/out-of-order/missed events against durable Workbench state, and verify recovery after restart. Mission Control must remain the primary user interface; ALIVE remains source authority and Workbench remains the mutation/transaction authority.

Before opening AR-05, complete the bounded AR-04 operational follow-through:

1. Start the updated Workbench using Mission Control's supported managed process flow on a free configured port; route Mission to that instance using the supported backend restart contract.
2. Verify active process/revision and the proposal state, validation, approval, apply, undo, and candidate routes.
3. Use the retained proposal against `ar04a-r2-isolated-distillation`; record Writer receipt identity, exact approval, before/after hashes, ALIVE readback, duplicate apply, undo, and restored baseline.
4. Rehash `C:\books\distillation\content\books\distillation\06-chapter.md` and confirm no change.
5. Run the blocked focused Mission backend suite under its configured test runner and request an independent Worker engineering review only after route and budget preflight; keep cumulative investigation use under $5.00.

Do not treat the current implementation tests as proof of the live isolated edit. Do not edit or publish a canonical manuscript in AR-05.
