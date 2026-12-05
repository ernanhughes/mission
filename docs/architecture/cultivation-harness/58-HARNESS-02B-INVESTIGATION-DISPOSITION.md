# HARNESS-02B — Failed Worker route investigation disposition

**Recorded:** 2026-12-05 02:00 UTC  
**Authority:** Owner-supplied zero-inference investigation commission accompanying the first operational experiment assessment, read with later owner authorization 57.  
**Disposition:** Root cause confirmed; original experiment remains stopped and route qualification remains unestablished.

## Confirmed execution boundary

The first passage-free route probe reached Worker once. The raw retained Worker result and usage-call record correlate to the same request and operation:

| Field | Verified value |
|---|---|
| Mission execution | `wx:hc:4a450f295c65c3029cf6417812b81100` |
| Worker request | `wrq_bed821dc77e642b388d345c1f4cf6395` |
| Worker execution | `1669f978-5677-49d0-9eeb-b9c7752b1de6` |
| Worker usage call | `clc_5a5c0b0e9346` |
| Work Envelope / operation | `we:44ccc3ebd17749fa` |
| Route / policy | `default_deepseek_go` / `harness.cultivation.generator` |
| Canonical requested and observed model | `opencode-go/deepseek-v4.1-flash` |
| Worker result | `SUCCEEDED`; `{"probe":"ready"}`; 142 total tokens |
| Mission's original outcome | `outcome_unresolved`, stage `worker_response` |

Worker's response places the short model name in `observed.model=deepseek-v4.1-flash` and the canonical ID in `observed.id=opencode-go/deepseek-v4.1-flash`. Mission compared the short alias to the full canonical ID and rejected the response. This confirms a Mission response-validator defect, not a Worker route failure. The first operational experiment remains a negative end-to-end Mission qualification result.

The exact original request body was not durably present in the Worker job record (`job.request` was empty). The constructed request shape and fixed probe content were recoverable from Mission's implementation and records, but this is not byte-exact request capture. The Worker local execution-ledger endpoint returned HTTP 404. The authenticated in-memory result and persistent usage-call record did provide correlated response and usage evidence. Mission's execution-artifact endpoint also returned 404 because it depends on that absent ledger. The Mission log contains a timestamped 404 observation for `/v1/executions/{request_id}` and no additional provider-side execution or billing evidence.

## Evidence integrity and billing

| Preserved raw artifact | SHA-256 |
|---|---|
| `evidence/HARNESS-02B-original-probe/worker-result.json` | `4699dff165156901a20af6059da7062b66d95da79704bd3c4b980c1afbcb4332` |
| `evidence/HARNESS-02B-original-probe/worker-usage-call.json` | `064b2c195bf6c5e731f7fc19b5c363fbf084a94abf4b094da0f2cdc6aa5a7cf6` |

The usage-call record reports 99 input, 43 output, 35 reasoning and 142 total tokens. Worker reports an allowance-equivalent estimate of `$0.00004065`, not a provider invoice. Provider billing remains unknown and actual billed cost remains null. Worker reports successful execution; its separate `inference_executed` field was `UNKNOWN`, so provider-side inference is not asserted beyond Worker-reported execution evidence.

## Correction and reconciliation chronology

Document 57 later authorized correcting canonical identity validation, auditing response validators and recovery paths, running deterministic synthetic qualification, preserving the original evidence, and reconciling the original execution and reservation through supported lifecycle mechanisms. That work is present in local HEAD `26d4be79fe1021458bf163bc1c3536a0172275c4`. The original Mission unresolved marker was preserved; a separate immutable reconciliation event was added. Mission's application reservation was settled against Worker's `$0.00004065` allowance-equivalent estimate, with actual provider cost left null and billing unknown. This is not a route qualification event.

Synthetic verification used Worker HTTP serialization and Mission response validation without a provider call. The recorded results were 62 Worker tests and 32 focused Mission tests passing; Ruff and `git diff --check` passed. The Mission test invocation included cross-application serialization and recovery. No Worker restart occurred. Mission was restarted through the managed lifecycle under document 57 after evidence preservation and verification; this was a historical action under that later authorization, not a service operation for this investigation.

## Current resource and operational state

The last recorded reservation snapshot was at 2026-12-05 01:57 UTC. The DeepSeek probe reservation was settled at the allowance estimate. The other five `$0.50` reservations remained reserved and had expiry `2026-12-05T03:08:16Z`; no extension, renewal, cancellation or dispatch was made. Expiry does not reauthorize dispatch. The plan ceiling remains `$5.00`; no additional reservation was created.

Mission's latest recorded cultivation status after reconciliation was `dispatch_enabled=false`, with route qualification `not_recorded`. Workbench pairing showed `owner_action_required` to this agent session; its pairing state is tab-local. A read-only managed status snapshot observed Worker, Writer and Alive healthy, and Workbench in an identity conflict on port 7420 (PID 28556); the status output did not complete Mission's section. No process was stopped or restarted during this investigation. The Workbench conflict is not evidence about the original route execution.

## Disposition and limits

- Confirmed root cause: Mission compared the Worker short alias to the canonical model ID in the wrong field.
- Original Mission outcome: unresolved marker preserved; separate evidence reconciliation exists.
- Worker result: successful according to Worker result and usage-call records.
- Provider billing: unknown; `$0.00004065` is only an allowance-equivalent estimate.
- Route qualification: not established; no second route probe or Luna probe was made.
- Editorial calls: zero of four; no manuscript passage was disclosed; no alternatives, Writer receipts, independent assessments or Workbench proposals were produced.
- No retry, fallback, model invocation, new reservation, Worker restart, manuscript mutation or HARNESS-03 occurred.
- No commit or push was initiated for this investigation. Local HEAD already contains the earlier correction commit; pre-existing uncommitted changes included three test files and two raw evidence artifacts; this report, document 56 and the handoff also remain uncommitted.

Any continuation requires a separate owner decision and fresh operational preflight. Existing reservation expiry cannot serve as automatic dispatch authority. This report authorizes no continuation.