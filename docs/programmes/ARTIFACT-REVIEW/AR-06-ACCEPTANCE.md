# AR-06 — Acceptance assessment

**Verdict: PARTIAL IMPLEMENTATION; not accepted as a conversational vertical slice.** Seven read-only tools are live, and the persistent chat executor contains a bounded Worker-backed tool loop. The service has restarted in the owner-directed no-password loopback mode. Latest transport changes compile; their fixture rerun is deferred because the focused loop module is marked long. No authenticated live conversation or proposal admission has been demonstrated.

| Gate | Decision | Evidence |
|---|---|---|
| Registered-book read through Mission | Pass for API capability | Managed `/api/mission-tools` listed 34 books without paths; exact isolated project resolved. |
| Current chapter read | Pass for API capability | Current capture and source digest are rechecked around reads. Model-facing retrieval returns up to three matching excerpts capped at 4,000 characters with offsets and source identity. |
| User-directed chapter discussion | Not run | Worker route and persistent JSON-schema-validated tool loop are implemented in Stephanie. Managed restart is verified; live multi-turn use remains unverified. |
| Worker-backed suggestion and bounded budget | Partial | The loop is Worker-only, privately preflighted per call, and reserves/reconciles against a persistent `$5.00` cap. Deterministic budget exhaustion is tested. No user-directed suggestion was generated. Prior aggregate allowance-equivalent estimate is `$0.003922925–$0.006299350`; current investigation reservations total `$0.056299350` including one Luna timeout with unknown usage. Worker quota/invoice state remain unknown. |
| Durable Workbench proposal and idempotent retry | Not run | Managed Workbench home cannot see the earlier qualification conversation; no new admission was attempted. |
| No Stephanie approval/apply/undo capability | Pass for tool registry | Manifest exposes seven read tools; there are no approval/apply/undo tools. Mutation endpoints were not exercised from Stephanie. |
| No arbitrary filesystem access | Pass for tool inputs/outputs | Identifiers are registry-bound; paths are not accepted or returned by the tool API. Unit tests reject traversal and unregistered chapters. |
| Browser walkthrough | Not run | No screenshot |
| Stephanie deterministic loop tests | Partial | The earlier Worker chat adapter plus Mission tool/context command passed 21 tests in 2.81s, before changing paid-route execution from `structured.v1` to raw Worker transport with local schema validation. The updated loop assertions compile but were not rerun; `tests/test_worker_chat.py` is marked `long` and excluded from routine runs. |
| Local authentication | Owner-directed waiver | User asked to remove password/authentication. `.env` uses `SIS_AUTH_DISABLED=true`; app binds to `127.0.0.1`, insecure remote auth acknowledgement is false, and `/api/mission-tools` plus `/chats` return HTTP 200 without login. This waives the earlier authenticated-owner condition for local use. |

Do not call AR-06 accepted until the managed Worker chat has a live multi-turn conversation, user-directed suggestion, durable proposal readback/idempotency, and browser walkthrough with reproducible evidence. The owner has waived password auth only for the loopback local service. No long corpus suites were run.
