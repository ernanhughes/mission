# HARNESS-02B — Route probe failure and stop record

**Recorded:** 2026-12-05  
**Authority:** Documents 49–54 and the owner's continuation instruction on 2026-12-05.  
**State:** STOPPED after the first passage-free route probe failed. No editorial calls were made.

## Verified approval and exact work scope

Mission's live proposal record is `wp:prospective:c7c59fc9e738641141b4bc78`, version 1, scope hash `9fcafe90d5fd15432663de2b`. Its event history contains the genuine human event `ready_for_review → approved` by Ernan Hughes at `2026-12-05T00:46:25.827529+00:00`, followed by the separate human `approved → queued` manual handoff at `00:47:01.158969+00:00`. The current scope hash still matches version 1. The manual handoff did not execute model work.

Mission registered active Work Envelope `we:44ccc3ebd17749fa`, version 1, under `HARNESS-EVOLUTION-01/HARNESS-02B`, bound to the exact approved proposal scope, its acceptance criteria, objective `obj:prospective:c7c59fc9e738641141b4bc78`, and the imported finding `wf:imported:c7c59fc9e738641141b4bc78`. The imported finding preserves Writer's external finding `edfinding:946d2a3c2a26dc70` and the report, fingerprint, source digest and lines in its evidence references.

## Provisioning and preflight

Mission provisioned six reservations, `$0.50` each, `$3.00` total under the `$5.00` investigation ceiling. The two passage-free probes, one generation and three evaluations are each bounded to their approved Worker route and policy. The reservations expire at `2026-12-05T03:08:16Z`. Catalogue cost figures are allowance-equivalent estimates from the observed 2026-11-08 schedule, not invoices:

| Operation | Route | Estimate | Reservation |
|---|---|---:|---:|
| Probe | `default_deepseek_go` | `$0.0001536` | `$0.50` |
| Probe | `default_luna_go` | `$0.00072` | `$0.50` |
| Generation | `default_deepseek_go` | `$0.0009` | `$0.50` |
| 3 evaluations | `default_luna_go` | `$0.00072` each | `$1.50` |

The total estimated allowance equivalent for all six operations is `$0.0039336`. Provider billing and current quota were not observable. Worker reported ready with bounded result retention enabled. Both configured routes were active and marked `private`, but route/model availability, authentication and quota were `unknown`, as intended for the passage-free probes.

Mission's fixed source preflight passed for Candidate 2, Chapter 17, lines 387–400, source SHA-256 `ca7fcd29f162acb7761aca8a54fe255f5b816b036d15e3d1fd99b5a2af8b591e`, purpose revision `1.0.0`, and objective “How to recover from failures.” Writer returned the exact report `edit-20261204T005824203220Z-2fddb251c810`, fingerprint `2fddb251c810768e32830a9bdd98bae0ee80c8e34f8545b0f761ca76753b0138`, current and non-stale, covering 30 chapters with no partial state or errors and containing the exact finding and line range. Workbench's Chapter Improve configuration was enabled, and its process was running with `--author-decisions`; the owner reported interactive pairing complete. Workbench's pairing session is tab-local: an unauthenticated check from this agent session returned `paired: false` and cannot inspect the owner's browser tab. Mission's summary endpoint also retains a static `owner_action_required` label despite the enabled configuration. No Workbench model was invoked.

Focused Mission tests after the bounded finding-provenance gate correction: `test_work_envelope.py::test_harness_r1_reservation_plan_requires_owner_approval_and_is_bounded`, `test_harness_cultivation_api.py`, and `test_harness_book_purpose.py::test_work_envelope_verification_uses_authoritative_active_exact_scope` — **4 passed**. Ruff and `git diff --check` passed. Mission restarted through `D:\tools\mc.bat restart mission` and reported healthy/ready as PID `42908`.

## Actual probe result

The first coordinator submission was blocked before dispatch with `dispatch_attempts: 0` by a Mission mapping defect; it contacted no Worker route and consumed no reservation. That was corrected narrowly: the external Writer finding is now matched through the exact evidence references on its persisted `wf:imported:` record, and the envelope digest check uses the approved proposal's acceptance criteria. The correction was tested and Mission was restarted.

The subsequent authorized probe operation dispatched exactly once for `default_deepseek_go`. It returned:

```text
status: route_probe_failed
dispatch_attempts: 1
retry_permitted: false
route: default_deepseek_go
reason: Worker response did not confirm the requested model route
```

Mission persisted execution `wx:hc:4a450f295c65c3029cf6417812b81100` with status `outcome_unresolved` and stage `worker_response`. It recorded no Worker output/cost evidence and did not settle the claimed `$0.50` reservation. The Worker local execution-ledger endpoint was not configured (`GET /v1/executions` returned 404), so the observed model and provider charge for that request cannot be determined. The `cost_usd: 0.0` on Mission's Work Outcome link is not provider-billing evidence. Provider billing remains unknown.

The second probe was not dispatched because the first failed. Route qualification remains absent. The first reservation is claimed and unresolved; the other five remain reserved. No retry, fallback or further inference was made.

## Editorial outcome and retained artifacts

The four conditional editorial calls did not run. No manuscript passage was sent to any model. Consequently this run produced no alternatives, Writer validation receipts, independent assessments, pending Workbench candidate proposals or cultivated candidate outcome. The only persisted execution result is the unresolved passage-free DeepSeek route probe described above. No canonical manuscript change, unrelated application change, commit or push was made.

HARNESS-02B is **blocked at route qualification**. The user-authorized stop condition has been reached. Do not dispatch the Luna probe or any editorial call, retry the DeepSeek route, choose a fallback, or change the manuscript under this authorization. No new readiness programme or HARNESS-03 was started.


## Corrective evidence addendum — 2026-12-05

The earlier diagnosis above that Worker failed to confirm the route and that model identity/output/cost evidence were unrecoverable is superseded by document [56 — Worker route failure investigation](56-HARNESS-02B-WORKER-ROUTE-FAILURE-INVESTIGATION.md). The response and a persistent Worker usage-call record were recovered after this stop report was written.

Worker reports a successful `default_deepseek_go` execution of `opencode-go/deepseek-v4.1-flash`, with output `{"probe":"ready"}` and 142 total tokens. Its response placed the short alias in `observed.model` and the canonical full identity in `observed.id`. Mission compared `observed.model` with the full ID and falsely rejected the response. Accordingly, the route execution succeeded at Worker, while the end-to-end Mission probe remained unqualified and the original Mission execution remains `outcome_unresolved`. Preserve that original operational state; do not retroactively mark it accepted or settle/release its reservation.

The estimate `$0.00004065` is a Worker catalogue allowance-equivalent estimate, not a provider invoice. Provider billing remains unknown. The `$0.50` probe reservation remains claimed/unresolved in the execution record; no settlement or release was performed. No second route probe or editorial calls were made. See document 56 for evidence IDs, retained-result limits and the zero-inference synthetic reproduction.
