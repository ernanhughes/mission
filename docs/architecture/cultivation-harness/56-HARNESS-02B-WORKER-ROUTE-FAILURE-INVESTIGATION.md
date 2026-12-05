# HARNESS-02B — Worker route failure investigation

**Recorded:** 2026-12-05  
**Authority:** Owner continuation under documents 49–54; bounded zero-inference investigation requested with the first operational experiment assessment.  
**Disposition:** Root cause confirmed in Mission's Worker response validation. The original Mission execution and reservation remain unresolved and unmodified.

## Finding

Worker successfully executed the first synthetic, passage-free probe using `default_deepseek_go`. It returned `worker.work-result.v1`, `AWAITING_ACCEPTANCE`, execution `1669f978-5677-49d0-9eeb-b9c7752b1de6`, and output `{"probe":"ready"}`. The persisted Worker usage record independently reports `SUCCEEDED` for the canonical model `opencode-go/deepseek-v4.1-flash`.

Mission falsely rejected that valid response. In `backend/mission_control/harness_runtime.py`, the probe validator compares `model_execution.observed.model` with the full configured model ID `opencode-go/deepseek-v4.1-flash`. Worker serializes the short name `deepseek-v4.1-flash` in `observed.model` and the full canonical ID in `observed.id`. The exact response therefore met the route identity in `observed.id`, but failed Mission's comparison. Mission then persisted `outcome_unresolved` at stage `worker_response`.

This means the route itself returned a successful result, but Mission did not qualify or record it as an accepted route probe. The user-authorized stop condition was reached at Mission's response-validation boundary. The original experiment remains a negative operational outcome for the end-to-end Mission path, not evidence that Worker could not execute the route.

## Correlated execution evidence

| Evidence | Observed value |
|---|---|
| Proposal | `wp:prospective:c7c59fc9e738641141b4bc78`, version 1, scope hash `9fcafe90d5fd15432663de2b` |
| Work Envelope / operation ID | `we:44ccc3ebd17749fa` |
| Probe authorization / reservation | Proposal above; reservation `hcr-d6ee3d2fe8d64c83b398466d6bc16072` |
| Mission execution | `wx:hc:4a450f295c65c3029cf6417812b81100`, `outcome_unresolved`, `worker_response` |
| Mission submission / correlation | `h02b-probe-deepseek-20261205-01` / `h02b-probe-deepseek-corr-01` |
| Worker request ID | `wrq_bed821dc77e642b388d345c1f4cf6395` |
| Worker execution ID | `1669f978-5677-49d0-9eeb-b9c7752b1de6` |
| Worker job | `AWAITING_ACCEPTANCE`; `mission-control` / `HARNESS-02B` |
| Requested route / policy | `default_deepseek_go` / `harness.cultivation.generator` |
| Requested identity | provider `pi`; model `opencode-go/deepseek-v4.1-flash` |
| Observed identity | provider `opencode-go`; `observed.model=deepseek-v4.1-flash`; `observed.id=opencode-go/deepseek-v4.1-flash`; family `deepseek`, source `verified_mapping`, mapping version `worker-families/2026-10-13-longcat`; `matches_request=true` |
| Worker result | `SUCCEEDED`; output `{"probe":"ready"}` |
| Usage | 99 input, 43 output, 35 reasoning, 142 total tokens; 1,634 ms; `pi-rpc`; request dispatched |
| Worker allowance estimate | `$0.00004065`, catalogue schedule `opencode-go-catalogue-2026-11-08`, `totalFromProvider=false` |
| Provider billing | Unknown. No invoice or provider billing observation is available. |

Worker attempt metadata says `request_dispatched: true`, `request_admitted: YES`, and `inference_executed: UNKNOWN`; this investigation treats those as reported fields, not independent proof of provider-side inference. The output, successful Worker execution status and usage ledger are direct Worker observations.

## Evidence recovery and retention limits

The Worker in-memory `GET /v1/jobs` and `GET /v1/work/{request_id}` endpoints recovered the matching job and full result. The enabled persisted usage-call endpoint returned `worker.usage-call.v1`, call `clc_5a5c0b0e9346`, correlating the request, operation, stage, route, canonical requested/observed model, successful status and token counts.

The Worker local execution-ledger endpoint `GET /v1/executions` returned 404. Mission's `/api/harness/executions/{request_id}/artifacts` also returned 404 because it depends on that absent Worker execution ledger. These failures did not mean the result was unrecoverable: the in-memory Worker result and persistent usage-call record were available.

No protected `harnessResultRetention` artifact was created. For this request, `metadata.result_retention.opt_in` was false, and the request was a HARNESS-02B probe rather than an eligible retained HARNESS-02A-R1 execution. Do not expose or retrieve the protected retention key. The probe's exact transmitted HTTP body is not durably captured in the Worker job record (`job.request` is empty); Mission source establishes the constructed request shape and the synthetic objective. The Worker request ID, exact route/policy, result and usage record are recovered.

The Work Outcome usage/reservation store reported `$3.00` reserved across the plan, `$0.00` settled allowance, unknown provider billing and no actual billed amount. The DeepSeek probe reservation was `$0.50`, estimate `$0.0001536`, and was claimed against the unresolved Mission execution. The other five `$0.50` reservations remained reserved in the execution snapshot. Mission's `cost_usd: 0.0` on the unresolved Work Outcome is not a provider charge observation. No reservation was settled, released or altered during this investigation.

## Deterministic synthetic reproduction

A no-network, synthetic response-contract reproduction was run against the validator's conditions. It reproduced the failure when the Worker-compatible response placed the short alias in `observed.model` and the expected canonical ID in `observed.id`. A canonical-identity predicate accepted that exact shape while still rejecting missing route metadata, unexpected identity, provider failure, missing observation and missing output. Separate cases preserved the distinction between a recoverable response needing contract validation and an unrecoverable response that remains unresolved without retry. All assertions passed. No provider or Worker inference call was made for this reproduction.

The reproduction also confirms that route identity evidence and usage/billing evidence are separate: a persisted usage record can establish model usage while actual provider billing remains unknown.

## Root cause and corrective recommendation

**Confirmed defect:** Mission reads the wrong field for full model identity. The comparison at the route-probe response boundary expects the provider's canonical identifier in `observed.model`, but the Worker contract separates a short `model` name from canonical `id`.

A minimal future correction should validate the requested route against its request metadata and compare the returned canonical identity using the Worker's documented stable field (`observed.id`, or another explicitly contract-pinned canonical field). It should retain fail-closed checks for request correlation, successful status, execution ID, output schema, route and policy, and reject absent or unexpected identity. Add focused Mission tests for canonical ID plus short alias, canonical ID in the legacy field, missing route metadata, unexpected identity, provider refusal/failure, absent observed evidence/output, and response loss. Confirm the Worker serialization contract in its own tests. Do not treat the actual unresolved record as retroactively accepted merely because its result was later recovered.

For future bounded passage-free probes, decide and test whether a narrowly scoped, explicitly authorized retention artifact should be opted into. Otherwise document the in-memory recovery and usage-ledger paths and their retention limits. No retention policy or production behavior is changed here.

## Scope and action record

No production code, runtime configuration, service state, reservation, original Mission outcome or manuscript was changed. No retry, second route probe, Luna probe, editorial invocation, fallback, canonical manuscript operation, commit, push or HARNESS-03 work occurred. The four editorial calls and their alternatives, Writer receipts, independent assessments, Workbench proposals and cultivation outcome do not exist because the stop condition prevented them.

Document 55 remains the contemporaneous operational record; its earlier diagnosis is corrected by the addendum below, while its original `outcome_unresolved` and stop record are preserved. This report does not authorize another model attempt or production correction.

## Later authorized correction and reconciliation

Document 57 subsequently authorized and completed a bounded Mission contract correction, synthetic qualification, evidence preservation, and supported execution/reservation reconciliation. The original unresolved marker remains preserved; a separate reconciliation event exists. Route qualification remains unrecorded and provider billing remains unknown. See document 58 for the chronology, artifact hashes and current limits.
