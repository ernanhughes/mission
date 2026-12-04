# 07 — Communication

## Observed mechanisms

The ecosystem uses local HTTP APIs, CLIs, versioned JSON exports, database read adapters, Worker requests, Pi JSONL RPC, Mission workflow events and ALIVE's PostgreSQL event log/outbox plus ZeroMQ/WebSocket wake-ups. There is no evidence that one general durable event fabric serves every application.

ALIVE is particularly instructive: source describes an ordered durable DB event log and outbox, while ZeroMQ PUB/SUB can drop notifications; clients reconcile against persistent history. Reusing the notification channel as a command queue would lose work. Mission MC10 already has durable workflow events and correlation, but only within a bounded workflow contract.

## Proposed split

- Queries: owner-authorized read API/export with source revision and observation time.
- Commands: explicit, versioned request to the owning application; declared side effects, scope, idempotency key and authorization.
- Events: immutable owner-emitted facts with event ID, aggregate ID/sequence, occurred/recorded time, schema version, correlation/causation references and payload/artifact reference.
- Context: frozen input manifest with source revisions/hashes and disclosure scope.
- Delivery: at-least-once plus deduplication/replay if durable messaging is actually required. Otherwise use outbox + polling or existing synchronous API; do not claim exactly-once.

## Reliability and policy requirements

Every action path should specify timeout, cancellation boundary, retry policy, idempotency, backpressure, stale-read behavior, recovery, authorization, compatibility and observability. Query freshness and event delivery status are distinct. Persist the request before dispatch if recovery matters; persist result/evidence before acknowledging completion. Retain unknown outcome when transport failure makes execution ambiguous.

Do not introduce a model call where deterministic code suffices. Do not treat cross-application event delivery as authority. An event that “approval granted” should reference the underlying approval record; consumer cannot infer permission from a message alone.

## HARNESS-01 test questions

1. Can Mission trace a real Worker execution after Worker restart using owner artifacts?
2. Is an existing Mission event envelope sufficient, or is a minimum shared trace reference required?
3. What ALIVE operations can safely be queried/subscribed to without copying state?
4. Which current direct calls should remain direct?
5. What failures are idempotent and which require explicit human reconciliation?

No event schema or broker is authorized by this proposal.
