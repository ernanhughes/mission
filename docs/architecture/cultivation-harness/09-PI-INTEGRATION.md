# 09 — Pi integration

## Evidence

Pi is an agent toolkit/runtime with model API, agent loop, CLI/TUI and programmable interfaces. Existing integrations include Worker executors/provider adapters, Workbench JSONL-RPC sessions and ALIVE supervised Pi subprocesses. Pi Agents book/examples are pinned to 1.0.4. No current global runtime/version was queried.

Distinguish:
1. **Pi as agent engine** — session, model stream, tool call, extension/event lifecycle.
2. **Worker as governed gateway** — approved route/model, usage/cost record, execution backend and Work lifecycle.
3. **Mission as orchestration/governance** — intent, scope, approval, cross-system trace and human outcome.
4. **Application capability owner** — domain operations and state.

The first three are a working boundary hypothesis, consistent with prior HARNESS-EVOLUTION findings; HARNESS-01 must reconcile exact contract capabilities and authority.

## Qualification requirements

Before any shared Pi host is selected, record pinned runtime/package version; available SDK/RPC/extension contract; session persistence/resume behavior; effective model/provider and fallback; context visibility/compaction; tool registration and authorization; cancellation/timeout behavior; event ordering; usage reporting; and failure recovery. A book pin is not automatically a deployment recommendation.

## Runtime shape to compare

- Per-task ephemeral session: simpler isolation and reproducibility.
- Workflow-persistent session: continuity but more stale context and privacy risk.
- Explicitly selected hybrid: per-step context snapshots with a bounded session for a named task.

Evaluate against current Worker/Pi executor and Workbench session, not a new wrapper by default. Keep host policy and action authority outside the model/tool's self-reported intent. All calls go through Worker when the Worker route is selected; no direct provider calls from the harness.

## Cost and data

Per investigation maximum is $5.00, a hard application-side ceiling. Before later inference, confirm Worker route availability, data policy and estimate/reservation. Treat subscription/token allowance as an estimate rather than provider-enforced billing cap. Record actual usage and unknown provider billing/quota. A second model is optional only when it materially improves independent review; select cheap suitable routes. No local Ollama for editorial quality decisions. Muse Spark contributor is unqualified as an editorial default and needs synthetic requalification before reliance; book passage use is authorized but a private-data route is preferred when quality/cost allow.

No inference was made in HARNESS-00.
