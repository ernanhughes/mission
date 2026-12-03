# AR-06 — Stephanie capability contract

## Trust boundary

Stephanie is a conversational client. Mission Control owns project identity, source reads, Worker routing, proposal admission, and proposal state. Workbench owns review, approval, apply, and undo. Writer owns validation receipts. ALIVE owns live chapter snapshots and source events.

## Permitted operations

| Capability | Contract |
|---|---|
| List books | Read only; return registered project and book IDs, labels, and availability. |
| Read chapter | Use Mission's ALIVE-backed chapter API and return source digest/capture reference. No direct filesystem path. |
| Suggest edit | Only on an explicit user request, with source/capture/digest binding and current Worker preflight. Retain in Workbench as an inert proposal. |
| Read proposal | Read durable Workbench state through Mission. Clearly distinguish suggestion, validation, approval, application, and reconciliation. |
| Approve/apply/undo | Forbidden through Stephanie. Direct the user to Mission Control Review Studio. |

## Required invariants

- No arbitrary filesystem or database access from Stephanie.
- No caller-selected root, canonical path, project substitution, or qualification-principal promotion.
- Worker provenance must be verified by Mission's trusted ledger; request IDs from clients are correlation only.
- No model call without user intent, route/data-policy/cost preflight, and a bounded reservation below the cumulative `$5.00` investigation ceiling.
- A failed or unavailable read stays unavailable; never reconstruct chapter text or claim a proposal was retained without durable readback.
- Duplicate suggestion submissions with the same idempotency key return the same retained proposal.
- Stephanie must not expose approval or mutation tools even when upstream APIs are reachable.

This contract is a design constraint; it is not evidence that the integration has been implemented.
