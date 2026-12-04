# 06 — Application contracts

## Existing contract evidence

| Provider / participant | Existing interface | Contract strength / boundary | Proposed participation |
|---|---|---|---|
| Mission ↔ Worker | Worker POST /v1/work; Mission workflows and Harness APIs; H6 isolated route | Versioned request; some Worker job artifacts are in-memory; Mission approval and Work acceptance are distinct. See MC10-WORKFLOW-CONTRACT.md and HARNESS-EVOLUTION-01/H6 reports. | Reuse current request/result and link IDs; determine durable recovery and correlation gaps first. |
| Next → Mission/Work | Versioned Next research export (next/export.py, test_export_contract.py); Mission also has read-only DB compatibility adapter | Export is frozen evidence; DB adapter is not a stable API. Work README says producer work remains. | Prefer versioned export for repeatable workflows; preserve source IDs and uncertainty. |
| Check → Mission | PostgreSQL ledger read; Check CLI launch; Check is sole writer | Read-only integration; Check owns repair state/authority. | Expose observation and action request IDs, not copied mutable findings. |
| Writer → Mission/Workbench | Readability/quality report and source locators; Workbench owns review decision and author apply | Report can be stale/partial; source revision pinned; proposal is not author-approved edit. | Add revisioned references only after Writer public read contract is reviewed. |
| ALIVE → Mission/Stephanie | FastAPI, event history/outbox, WebSocket and workspace APIs | DB log durable; PUB/SUB notifications may drop; local owner model. | Evaluate narrow event references/history queries, never assume reliable delivery from pubsub. |
| Inspect → consumers | Read-only capability inventory | Description is not permission or verified action contract. | Capability discovery only; require owner-issued invocation contract and independent gate. |
| Workbench ↔ Pi | JSONL RPC and persistent transcript/session; docs/contract.md | Book chat is tool-free; proposals and author apply are separately governed. | Reuse human review and session evidence; don't use as invisible background orchestrator. |
| Stephanie ↔ Worker/Mission | Worker chat/execution services and Mission-specific tools | Current feature branch dirty; no unified participant/conversation-to-run lifecycle proven here. | User-directed conversation handoff with explicit context and action scope. |
| Worker ↔ Pi/OpenCode | Executors/provider adapters in src/executors, src/pi, src/models | Worker may host Pi executor or use Pi model route; distinction matters. | Preserve Worker route/accounting and clear engine identity/version. |
| Praxis / CoCoder / Rein | Separate evaluation/review artifacts and CLI/services | Different authorities; prior claims include limited and negative results. | Evaluator references with method and provenance, not “team consensus.” |

## Candidate participant manifest

A participant should declare only stable identity/owner/purpose/contract version; capability IDs and typed schemas; side-effect class; readiness and supported operation; authorization prerequisites; scope, timeout/cancellation and resource estimates; evidence/persistence references and freshness; idempotency/retry/recovery; and launch/contact mechanism managed by Mission.

This manifest is a proposal. A registry entry is not proof the service is available or action is safe. Invocation must be revalidated at call time.
