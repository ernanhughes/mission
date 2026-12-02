# AR-00 Evaluation plan

No baseline measurements have been collected; all percentages remain hypotheses. Record the task, artifact type, operator, tool versions, source/base revision and environment. Compare a representative existing workflow with the integrated slice under the same task and quality rubric. Do not claim improvement from one anecdote.

| Measure | Method / evidence |
|---|---|
| Human steps, review time, targeted revision time | Screen/session timestamps and counted user actions; same bounded task. |
| End-to-end latency and model cost | Correlation ID across MC/Worker/owner; requested and actual route, tokens, billed cost when known, cache and failures. |
| Quality and semantic preservation | Blind independent rating plus deterministic preservation checks; retain disagreement. |
| Stale target and wrong-target safety | Adversarial corpus with changed base, duplicate text, moved paragraph, line endings and concurrent update. |
| Unauthorized/out-of-scope mutation | Negative tests against owner API and canonical diff; target zero. |
| Provenance and retries | Every apply has owner receipt; duplicate/reordered command and timeout reconciliation exercises. |
| Event delivery/recovery | Kill/restart/disconnect injection, cursor/reconciliation comparison against owner truth. |
| Reuse/new code | Trace each shipped module/contract to owner evidence; count adapted/new components. |

Targets (zero unauthorized or wrong-target writes; stale detection on the full agreed corpus; retained provenance for every apply) are acceptance gates to demonstrate, not claims. 50% lower review time and 30% lower unnecessary inference cost are experiments with quality non-regression, not current results. Select short focused tests per participating repo; long suites are deferred unless specifically targeted or required by a release gate. No tests were run in AR-00.
