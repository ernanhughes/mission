# HARNESS-02A-R1 — Worker result recovery disposition

**Date:** 2026-12-04  
**Disposition:** Partial. Ambiguous dispatch is now durably terminal without automatic retry. Successful private Worker result recovery remains open.

## Worker retention audit

Read-only inspection of Worker `main` at `b588d80` found:

- `WorkerService` keeps complete `WorkResult` objects in its in-memory `results` map. `GET /v1/work/{id}` reads that map. The service also evicts completed entries when the in-memory job collection grows beyond 100, and process restart loses the map.
- The optional `ExecutionLedger` is append-only and bounded on read, but its summary schema contains result status, artifact IDs, resource evidence and digests, not private response content. For non-public-fixture execution, input/output digests are withheld. It cannot reconstruct the candidate response.
- `response_artifact_path` is translated for the `opencode-work` workspace plan. It is not a general durable response mechanism for the model executor used by the Harness generation route.

Therefore a successful response that is lost before downstream Writer/Workbench completion cannot currently be recovered from Worker after process loss without an inference retry. No Worker code, routing, model configuration or data-retention behavior was changed in this audit. The existing Worker working-tree change to `worker.models.yaml` was preserved.

## Bounded fail-safe added in Mission

Mission now closes ambiguous post-claim dispatch or malformed/lost-response cases as `outcome_unresolved` on the existing `WoExecutionLink` record. The update writes only a stage code and timestamp; it does not retain a prompt, source passage or candidate output. The reservation stays `claimed`, preserving the conservative spend commitment while outcome/billing is unknown. A duplicate request returns the existing execution status and is not dispatched again.

The lifecycle coordinator attempts this durable marker for both exceptions during the Worker dispatch call and invalid/incomplete Worker responses. The caller still receives `retry_permitted: false`; failure to persist the marker is surfaced separately as an outcome-recording failure.

## Verification

Focused synthetic qualification ran the cross-application fixture, Mission lifecycle tests, Mission Work Envelope tests and Workbench candidate-admission tests: **37 passed in 22.19 seconds**. It verifies both ambiguous stages, the terminal database state, retained reservation, duplicate claim behavior and no second dispatch. The same run covers document 42's LF/CRLF, Unicode (including a Unicode line separator inside a paragraph), trailing-newline, ambiguity and pending-proposal recovery cases.

The run used Workbench's Python environment with `PYTHONPATH` pointing to the Mission, Writer and Workbench source trees and disabled the unavailable Mission pytest plugin (`-p no:aitest.pytest_plugin`). Warnings were Starlette/httpx deprecation and Mission's uninstalled pytest timeout option; all tests passed. No live model call or production service was used.

## Remaining recovery gap

The terminal unresolved path prevents unsafe redispatch, but it does not meet the successful-result recovery target. Downstream recovery after Mission process loss still requires Worker-owned result retention and retrieval or a separately approved artifact contract. Before such retention is implemented, specify and test: opt-in scope, local access boundary, maximum result size, retention TTL/count, deletion behavior, and exclusion of prompts and unrelated outputs. Do not expose book passages to a provider or call a model to qualify this change. R1 remains open; HARNESS-02B is not authorized.
