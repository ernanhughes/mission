# AR-04-FINAL — Independent engineering review

**Reviewer route:** Worker `/v1/work`, `default_luna_go` → `opencode-go/gpt-6-luna`  
**Execution:** `18f50b56-b521-4a4c-a199-36ee726edf49`  
**Task:** `ar04-final-independent-review-20261202`  
**Verdict:** Do not approve for live use on the supplied evidence.

The review received the changed Mission and Workbench implementation plus focused tests, without book passages. Worker preflight reported `PROCEED_WITH_UNKNOWN_STATE`; quota/billing remained unknown. The conservative preflight reservation was approximately `$0.0038`; Worker later reported an allowance-equivalent range of `$0.0103443–$0.0167576`. The estimate remains under the `$5.00` investigation ceiling; it is not an invoice. No other AR-04-FINAL model calls were sent.

## Findings and follow-up

| Severity | Finding | Follow-up / status |
|---|---|---|
| P1 | Approval identity is local-process/browser intent, not authenticated human identity; Workbench endpoints were directly callable. | Added loopback same-origin + JSON checks to validation, approval, apply, undo, candidate admission, and the generic accept/undo routes for these proposals; Mission now checks origin before validation/admission and forwards same-origin context. This mitigates browser CSRF, not hostile local processes or human identity. **Still a live-use limitation.** |
| P2 | Writer receipt digest was only checked for presence and consistency. | Workbench now recomputes Writer's canonical receipt digest before trusting a receipt. The fixture emits the Writer-compatible digest and an altered-payload regression is rejected; focused tests pass. Real Writer integration remains unverified because the application routes are not deployed on the active Workbench listeners. |
| P2 | Worker request IDs and generation origin could be forged at direct Workbench candidate admission. | Candidate admission is now loopback/same-origin guarded and Mission verifies its own recorded Worker calls before forwarding. Workbench still does not independently resolve Worker IDs; any direct local caller able to originate same-origin requests remains inside the local trust boundary. **Residual risk documented.** |
| P2 | Expired exact approval could not be renewed for an unchanged proposal. | Expired, integrity-valid approvals can now be renewed; the old approval is preserved in `approval_history`. A focused regression test passes. |
| P2 | UI could retain stale receipt/approval state across selection changes or late responses. | Retained state now carries source-selection identity; async responses are ignored if proposal/source changed; pending controls are hidden for a different source; proposal retention is disabled during application actions. Frontend checks pass. |
| P3 | Retrying a durable admission with a fresh UUID could create duplicate proposals. | Mission now derives a stable idempotency key from the exact source, selection, Worker refs, and replacement. |

The reviewer also noted that current tests use a cooperative fake Writer and do not establish crash/concurrent-edit recovery or live deployment behavior. The existing journal transaction and fixture undo path pass focused tests; live recovery and the complete deployment integration remain unverified. The Workbench's active unmanaged processes were left untouched under the process-control boundary.
