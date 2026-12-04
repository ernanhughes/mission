# 12 — Evaluation

## What counts as evidence

Freeze task, source revision, policy, model route, prompt/context manifest, budget and evaluation criteria before comparison. Separate:
- development fixtures and scripted responses;
- deterministic validation and measured outcome;
- model-assisted assessment;
- independent evaluator assessment;
- human/author decision;
- production observation.

Passing tests demonstrates specified behavior, not practical superiority. Model agreement is not independence if models share inputs, rubric or failure modes. Missing evaluation is NOT_EVALUATED, never a pass.

## Candidate measures

| Measure | Operational definition |
|---|---|
| Effectiveness | Predeclared task criteria met; include failure/abstention denominator |
| Quality | Frozen domain rubric, evaluator identity, source revision and blind conditions |
| Reliability | Completion, error, timeout, cancellation, duplicate and ambiguous-outcome rates |
| Handoff completeness | Required objective, authority, context, artifacts, policy and outcome references present |
| Recovery | Correct terminal state and safe continuation after injected interruption; no false recovery |
| Context continuity | Required facts preserved with cited source/revision, not raw token retention alone |
| Knowledge retention | Later task uses correct retained record; separately measure whether it improves result |
| Integration effort | Human time and code/config change count for equivalent workflow |
| Cost | Reserved/observed/reconciled Worker use plus latency; unknown billing stays unknown |
| Regression / intervention | Regressions against existing baseline; human corrections, approvals and recovery actions |

## First comparison hypothesis

For one preselected task family, compare the current owner-application flow with a federated Mission/Worker/Pi flow. Same source snapshot, task, rubric and comparable budget. Randomize/counterbalance order where feasible; evaluators are blinded to condition if practicable. Keep holdout prompts/tasks out of development. Reserve the entire investigation below $5; if estimate or route is unknown, stop before inference.

Do not treat architectural complexity as benefit. Report both successful outcomes and resource/coordination burden.

## Gate

Accept a practical advantage only if the pre-registered primary measure improves beyond an agreed threshold without safety, provenance, cost or regression failure. Otherwise report no advantage / inconclusive and keep current path.
