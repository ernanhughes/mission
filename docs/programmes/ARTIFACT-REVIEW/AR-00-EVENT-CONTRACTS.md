# AR-00 Event contracts

## What exists / what is not established

ALIVE Fabric already has a versioned `fabric-event-v1` envelope (`event_id`, `instance_id`, optional `workspace_id`, `event_type`, `source`, `correlation_id`, optional `causation_id`, timestamp, payload; persisted journal adds sequence number), authenticated HTTP ingestion, ordered journal history, outbox publication, consumer checkpoints and Python/TypeScript SDKs. See `C:\Projects\alive\docs\fabric\FABRIC-02-DURABLE-PUBLICATION.md`, `FABRIC-02-REPLAY-AND-RECOVERY.md`, `FABRIC-03-CONSUMER-INTEGRATION.md` and `FABRIC-03-FINAL-REPORT.md`. ZeroMQ is explicitly a lossy wakeup/notification transport; consumers reconcile from the authoritative journal and ACK after an idempotent durable effect. The app SDK/contract has meaningful reuse potential.

Limits remain: FABRIC-03 says production is NO-GO; an event mapped into Mission Control activity was not demonstrated, deployment credentials/roles and cross-host transport remain unqualified, and operational fault-injection gates remain. Mission Control must not assume its existing workflow events or Stephanie's local ZeroMQ broker automatically participate in this fabric. Confirm deployed Fabric revision, credentials, manifest, MC adapter status and event vocabulary before activation. Do not design a second event envelope or message bus.

## Contract requirements for any future event

Use the existing versioned envelope and schema; put artifact owner and stable ID, source revision, review/proposal ID, payload digest and status in the typed payload with source/correlation/causation as defined by Fabric. Avoid copying manuscript content or secrets into broadcast payloads. Add a new event type only after checking the event catalogue and agreeing owner semantics.

Separate notification facts (`proposal.created`, `validation.completed`, `change.applied`) from commands (`apply.requested`). A command requires authenticated authority and owner-side policy; bus transport never supplies approval. Consumers deduplicate by event ID, tolerate duplicate/delayed/out-of-order notifications, persist their cursor/receipt as supported, and reconcile from source-of-truth APIs after gaps or restart.

## Recommendation

Do not create a new event system. Reuse ALIVE Fabric's envelope, authorized producer/consumer credentials, SDK/history/checkpoint contracts, and ZeroMQ wakeup where operationally supported. First inspect its event catalogue/manifest, map MC identity/projection, prove idempotent reconciliation and close its independent/production gates. The MC source-of-truth API remains review-state authority; Fabric events are notifications/evidence, not approval commands.
