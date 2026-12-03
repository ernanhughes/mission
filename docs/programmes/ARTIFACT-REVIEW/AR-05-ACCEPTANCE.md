# AR-05 — Acceptance decision

**Verdict: PARTIAL ACCEPTANCE.** The isolated AR-04 application and undo workflow, Writer authority receipt, Mission-to-ALIVE reconciliation, duplicate mutation behavior, and post-change ALIVE restart/read-back were demonstrated. Full AR-05 is not accepted while direct ZeroMQ consumer delivery, out-of-order/missed-event recovery, Workbench restart in the applied state, canonical operator identity, independent review, and Stephanie's vertical slice remain open.

| Gate | Decision | Evidence |
|---|---|---|
| A. Application lifecycle and deployed compatibility | Partial | Worker, Writer, ALIVE and managed Workbench healthy; Mission healthy but manual. The managed 7420 service now lists and selects the Writer-registered isolated project by project ID. The previously retained proposal conversation is still in a different Workbench home and cannot yet be recovered by the managed process. |
| B. Live isolated editorial application | Pass | Retained candidate validated, scoped approval recorded, actual isolated apply/read-back completed. |
| C. Writer validation and Workbench authority | Pass for isolated qualification | Immutable Writer receipt verified through Workbench; approval binds exact source, original, replacement and receipt. Principal is qualification-only (`human_verified=false`). |
| D. Verified read-back and undo | Pass | Applied SHA observed; exact undo restored isolated baseline; duplicate apply and undo did not mutate again. |
| E. ALIVE source reconciliation | Pass for Workbench apply/undo | Mission refreshed and read the chapter after both operations; ALIVE returned matching chapter hashes and durable source events. |
| F. ZeroMQ event integration | Partial | ALIVE's existing journal recorded each `source.live.refreshed`; no external subscriber receipt was captured. ALIVE's PUB/SUB notifications are wake-up hints; journal replay is authoritative. |
| G. Duplicate/out-of-order event handling | Partial | Duplicate mutations were idempotent and source event sequence was ordered. Deliberate out-of-order consumer replay was not exercised. |
| H. Restart/missed-event recovery | Partial | Mission restarted with a pending proposal; ALIVE restarted after changes and returned the current restored bytes. Workbench's supported restart-state loader has focused coverage, but the live managed process cannot see the earlier conversation in the separate qualification home; applied-state live recovery and outage/missed-event replay remain unproven. |
| I. Mission Control usability | Partial | Mission API recovered and completed the lifecycle; no browser screenshot or end-user UI walkthrough was retained. |
| J. Independent engineering review | Not run | Worker route availability/cost state was unknown at preflight; no review inference was issued or accepted. |
| K. Stephanie readiness | Partial | Managed Stephanie exposes seven read-only Mission tools, including bounded passage search and current Writer evidence lookup. A synthetic Worker inference and independent Luna review succeeded; corrected combined allowance-equivalent estimate is `$0.003922925–$0.006299350`. The Worker-backed persistent conversation loop is implemented and deterministic-tested, but an authenticated live turn, managed proposal discovery/admission, and authenticated owner identity remain unproven. |
| L. Canonical source protection | Pass | Canonical SHA remained at baseline throughout the isolated test. |

## Remaining acceptance work

Capture a real ZeroMQ subscriber receipt for the actual apply and undo notifications and prove journal replay after a subscriber outage, duplicate and reordered hints; recover the earlier proposal from the managed Workbench home and restart Workbench while it is applied; obtain a bounded independent Worker review after route/cost preflight; configure a Worker-only Stephanie conversation route; and establish authenticated human operator authority before canonical edits. The read-only Stephanie API slice is live, but conversational acceptance remains open. Same-origin browser headers and loopback access are request-origin defenses, not authenticated owner identity.
