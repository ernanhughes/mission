# 05 — Target architecture

**Recommendation:** carry a federated composition hypothesis into HARNESS-01; do not freeze a new universal runtime yet.

Human operator uses Mission Control for intent/authorization/trace and Stephanie for user-directed conversation. Mission sends an approved, bounded request to Worker. Worker applies route/resource governance and invokes Pi/OpenCode or another declared executor. Domain applications provide their own capabilities, state and evidence. Named evaluators return evidence to the owning records; Mission links the outcome and presents it. These arrows are proposed; current integrations are uneven.

## Alternatives

| Option | Benefits | Costs / reason to defer |
|---|---|---|
| New central harness service | Simple conceptual home | Duplicates Worker, Mission, ALIVE and domain services; new uptime/schema burden |
| Put all capabilities inside Worker | One execution gateway and route governance | Worker would absorb project intent, human operations, domain semantics, knowledge and evaluation it does not own |
| Adopt complete external Pi Harness | Broad observability/orchestration vocabulary | Overlaps existing stack; AGPL project; migration/license/data contracts unqualified |
| Federated composition with thin shared trace | Reuses existing state and APIs; incremental | Requires precise identity, version, authorization, policy and outcome crosswalk |
| Keep point integrations only | Lowest new complexity | No consistent team identity/trace or reusable participant contract across new workflows |

## Proposed responsibility boundary

- **Mission:** ecosystem registry/overview, workflow objective, authorization and durable cross-system trace; preserve read/write distinctions and operator controls.
- **Stephanie:** conversation, context selection and user-directed handoff; cannot silently gain application write authority.
- **Worker:** execution gateway, model selection/usage policy, executor lifecycle and Work/Evidence/Verify/Proof records when applicable.
- **Pi:** agent runtime/session/tool execution inside selected Worker or application boundaries; not a new cost/permission owner.
- **Applications:** domain state, capability contracts, evaluation semantics and source evidence.
- **ALIVE:** candidate event/experience patterns, not assumed universal bus; durable DB history remains distinct from lossy wake-up delivery.
- **Praxis / Check / CoCoder / Writer:** named evaluation roles only where independence, evidence and owner authority are explicit.

## First seam to qualify

A versioned cross-system trace envelope referencing (not copying) owner records: trace and parent IDs, objective revision, participant/capability IDs, request/run IDs, authorization reference, effective policy/config revision, context/artifact references, state/event sequence, resource estimate/reservation/observed use, evaluation and human decision. Exact fields are a HARNESS-01 question; do not create another DTO if Mission Work Outcome plus Worker identifiers suffice.

## Risks

Centralization in Mission can make it authoritative for facts it cannot verify. Centralization in Worker confuses execution with approval. Repeated agent consensus can masquerade as independent evaluation. Event notifications can be lost. Shared project knowledge can go stale. Pi version drift can undermine book evidence. Provider cost/quota may be unknown even when application reservations are bounded.
