# AR-05 — Event and reconciliation contract

## Selected path

Workbench remains the sole manuscript mutation executor. After its apply or undo endpoint returns success, Mission reads the retained proposal identity, asks ALIVE to refresh the registered Living Book through the existing `POST /api/v1/living-books/{book_id}/refresh` contract, then reads the chapter back from ALIVE. Mission returns the capture reference and chapter SHA-256 as reconciliation evidence.

ALIVE's durable journal/outbox remains authoritative. Its existing ZeroMQ publication is a wakeup hint; consumers recover from the journal and reconcile against the current source. Duplicate refreshes must not cause another manuscript mutation. Fabric remains unactivated. No competing event schema, bus or registry is introduced.

If the Workbench transaction succeeds but ALIVE is unavailable, Mission returns the successful transaction with `reconciliation.status = "pending"`. The caller must retry reconciliation/read-through, never the manuscript mutation as a way to repair a notification failure.

## Qualification status

Live apply and undo each caused an ALIVE `source.live.refreshed` journal record. Mission read back the applied digest `f41af2665140c81768f14a11a611056842fff2b6eb9c8c292086ad6f2e38156e`, then the restored baseline digest. Repeated apply and undo were idempotent and did not write the manuscript again. The source refresh returned no new capture for duplicate operations. ALIVE was restarted after both change events and returned the restored chapter digest; the journal retained both source events.

This verifies the durable source-change path and read-through recovery, not delivery to an external ZeroMQ consumer. The publisher's event identities were observed in the journal, but no external subscriber receipt was captured. Out-of-order consumer replay, restart while Workbench still reported `accepted`, and a missed-event outage/replay scenario remain open acceptance gates.
