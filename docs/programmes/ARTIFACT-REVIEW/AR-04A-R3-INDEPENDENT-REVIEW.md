# AR-04A-R3 — Independent engineering review

**Status: NOT PERFORMED. This required gate remains open.**

## Attempt and result

The established independent review contract is Worker `POST /v1/work` with `execution.backend="model"`, `execution.policy="default"`, and eligible private Worker route `default_luna_go` (`opencode-go/gpt-6-luna`). The previous AR-03-R2 review used that route successfully for changed source and evidence; it does not review AR-04A-R3 changes and cannot be reused as this stage's sign-off.

Before a new request, the Worker health endpoint `http://127.0.0.1:7317/health` was checked and returned connection refused. The usual `D:\tools\mc.bat` launcher starts Worker plus Writer, Workbench, ALIVE and possibly Mission; that broad startup was not used. The Worker-specific `C:\Projects\worker\worker.cmd serve` launch was attempted, but the process manager rejected process creation by policy. Therefore no model preflight, `/v1/work` request, or provider inference occurred. No local Ollama or direct-provider substitute was used. There is no request ID, usage, or cost for an R3 review.

## Review packet to submit when Worker is available

Use the already established Worker `/v1/work` contract, private data policy, and GPT-6 Luna independent-review route after confirming current route availability and estimate. Keep the review within the $5 investigation ceiling; record reservation/estimate and actual Worker-reported usage. Do not send manuscript passage contents. Include actual changed source and diffs from Mission and Workbench, exact relevant focused test output, retained proposal/state digests, Writer validation JSON and limitations, the operator/approval and validation contracts, export boundary evidence, and this runtime recovery evidence.

Ask the reviewer to assess source binding, isolation, proposal identity/provenance, persistence and idempotency, operator authority, exact approval binding, Writer semantics/consumption, race/error handling, protected content, export limits, and absence of unintended write paths. Request explicit findings and readiness verdict for the narrowly declared AR-04B isolated scope. Resolve any material finding and update this report with request ID, route, cost estimate, usage, response digest, verdict and disposition. The old editorial critique is not an engineering review.

Until that review is returned and assessed, AR-04A does not pass its independent-review gate and AR-04B stays on HOLD.
