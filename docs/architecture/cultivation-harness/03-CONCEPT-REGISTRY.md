# 03 — Concept registry

Terms below are candidates, not a mandate to create a schema for each. Reference existing IDs and records where possible.

| Concept | Candidate meaning | Current evidence/owner | Question before standardization |
|---|---|---|---|
| Asset | Maintained software/book/knowledge object with stable identity | Mission Projects/books, Cultivation items; source bindings elsewhere | Which existing ID is canonical? |
| Project understanding | Versioned claims on identity, purpose, capabilities, state, quality, dependencies and constraints, each linked to evidence | Mission PROJECT-INTELLIGENCE.md and registries; Workbench knowledge projection; repo docs | What may be derived; who reviews claims? |
| Objective | Desired outcome with success/stop conditions | Mission Work Outcome/experiments; Worker obligations | One reference contract or cross-links? |
| Capability | Named action/query contract, owner, schemas, side effects | Worker strategies; Mission integrations; Workbench/Writer APIs; Inspect catalogue | Discovery must not confer permission. |
| Participant / role | Human or application/agent with differentiated responsibilities | Applications have domain roles; Worker strategies | Is role per project, workflow or task? |
| Episode / run | Cross-system attempt with correlation and causation links | Mission Work Episode/workflows; Worker request/work IDs; ALIVE runs | Durable root; representation of partial/unknown results? |
| Context | Exact/versioned input set available to a participant | Worker Context Viewer, Writer compiler, Workbench transcript, ALIVE world snapshots | Do not claim provider-visible content when unobserved. |
| Command / query | Intentional request or read operation | Existing APIs/CLI; proposals | Version, idempotency, timeout, cancellation, authority? |
| Event | Immutable statement that something happened, emitted by owner | ALIVE DB ledger/outbox; Mission workflow events; Worker artifacts | Delivery differs from persistence; replay/cursor semantics? |
| Knowledge claim | Statement with source, provenance, validity/freshness, epistemic status | ALIVE memories, ZeroModel artifacts, Writer/ECK, evidence ledgers | How to reconcile contradiction without overwriting history? |
| Evidence | Inspectable artifact supporting observation/claim/outcome | Worker Evidence/Proof, Mission artifacts, Writer findings, tests | What was observed, by whom, from which revision/policy? |
| Evaluation | Outcome against frozen criteria by a named method | Worker acceptance, Praxis evaluation, Writer validators, CoCoder | Independence and contamination explicit? |
| Policy / authority | Rule allowing an action within a scope/budget | Mission approvals, Worker route policy, Workbench author controls | Keep proposal separate from enforcement. |
| Transition | State change with actor, cause, prior/new state and evidence | Workflow state machines across systems | Local state machines remain authoritative. |
| Recovery / compensation | Safe response to interrupted/failed work, including reversible effects | Mission cancellation, Worker lifecycle, ALIVE restart | Local reversal differs from external irreversible effects. |
| Improvement | Candidate change passing independent checks and explicit owner acceptance | Workbench proposals/apply; Check isolated repairs; Writer reports | Proposal, test pass and confidence are not improvement. |
| Cost/resource use | Estimated, reserved, observed and reconciled use | Worker usage ledger, Mission budgets, ALIVE budgets | Keep unknown distinct; enforce $5 max/investigation. |

## Minimality test

Retain a concept only if at least two real systems need to exchange it and current references cannot express the requirement safely. A concept in a diagram does not justify a table, service or central owner.
