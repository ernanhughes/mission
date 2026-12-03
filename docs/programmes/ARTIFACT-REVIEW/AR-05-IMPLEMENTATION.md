# AR-05 — Implementation status

**Status: isolated AR-04 cycle complete; AR-05 reliability and independent review remain partial.**

## Completed in this pass

- Fixed Mission Control's proposal-state proxy. Workbench serves status at the proposal resource URL; Mission had incorrectly appended `/state`.
- Added post-apply and post-undo reconciliation through Mission's existing ALIVE Living Book refresh and chapter read contracts. The response reports `reconciled` with the refreshed capture and chapter digest, or `pending` if ALIVE cannot be reached. A successful Workbench mutation is never reported as failed merely because the following ALIVE refresh failed, avoiding unsafe mutation retries.
- Reused ALIVE's existing source refresh, durable event journal and ZeroMQ wakeup mechanism. No event bus or mutation executor was added.
- Added short routing and reconciliation tests.
- Applied Writer's guarded, additive candidate-receipt schema migration to the exact runtime database `writer` after the owner authorized database changes. Version 0 → 2; required columns, indexes and both immutability guards verified.
- Completed live Writer validation, qualification-scoped approval, apply, ALIVE read-back, duplicate apply, undo and duplicate undo on the registered isolated project. Both manuscript files are back at the baseline digest.

## Not completed

The live apply and undo emitted durable ALIVE `source.live.refreshed` records and Mission read the chapter back after each transaction. Duplicate operations made no second manuscript write. The ALIVE service restarted afterward and still returned the restored chapter digest. Direct ZeroMQ consumer delivery, out-of-order delivery, Workbench restart while applied, missed-event recovery after an outage, canonical operator identity and independent Worker review remain unqualified.

Mission is routed to the correctly configured isolated Workbench at `http://127.0.0.1:7426/`. The managed Workbench at port 7420 currently selects a different book and is not suitable for this isolated qualification.
