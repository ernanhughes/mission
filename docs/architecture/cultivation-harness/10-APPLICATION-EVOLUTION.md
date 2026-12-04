# 10 — Application evolution

Migration is incremental. No application change is authorized at HARNESS-00.

| Application | Reuse first | Likely contract work (hypothesis) | Avoid |
|---|---|---|---|
| Mission Control | Existing app registry, projects, Work Outcome, Harness H6, workflow approvals/events, Activity and evidence UI | Reconcile existing work with cross-system objective/correlation, policy provenance, recovery and operational activation | New central service or dashboard before finding a concrete missing contract |
| Worker | Request/result schemas, executor registry, route/data policy, usage ledger, Work/Evidence/Verify/Proof, strategies | Durable trace/result retrieval and common operation identity where real clients need it | Owning Mission approval, Writer context or universal memory |
| Pi | Existing Worker/Workbench/ALIVE adapters, session/tool interfaces | Pin version and establish host/event/tool authority boundaries | Treating Pi as the whole ecosystem harness |
| Stephanie | Existing Worker services, memory and Mission book/project tools | User-visible hand-off/context receipt, authorization and episode links | Silent tool expansion or duplicate Mission records |
| ALIVE | DB event history/outbox, run/world state, workflows and source controls | Narrow events/query contracts, replay cursor and measured retrieval effect | Claiming lossy PUB/SUB is durable or memory equals learning |
| Workbench | Pi RPC, transcript ledger, proposals, review and author apply/undo | Capability invocation receipts only if needed for real editor workflow | Autonomous manuscript mutation |
| Writer | Context compiler, deterministic report/evaluation and source locators | Versioned read contract/freshness receipt | Reimplementing editorial semantics elsewhere |
| Next | Versioned export and source IDs | Stable export compatibility and uncertainty/freshness | Mission direct DB as public contract |
| Work | Opportunity/qualification/action/outcome domain | Consumer/producer contract completion as independently prioritized | Harness writing commercial outcomes |
| Check | Isolated repair, budgets, PostgreSQL ledger and CLI | Action references and result linkage | Mission applying edits or changing Check finding status |
| CoCoder | Existing independent code review artifacts and CLI | Structured exact-commit review receipt | Substituting model confidence for evidence |
| Rein / Praxis | Retrospective integrity, frozen comparisons, effectiveness records | Evidence links and comparable-run contracts | Unqualified generic recovery or adaptive controller |
| Inspect | Read-only capability inventory | Owner-signed/validated invocation contract if ever needed | Executing discovered capability by description |
| ZeroModel | Deterministic artifact and validation patterns | Schema/revision reference as applicable | Calling deterministic reports open-world intelligence |

HARNESS-01 should select at most two participants plus Mission and Worker for the first implementation. Every proposed adapter must list owner, inputs, outputs, side effects, authorization, persistence, cost, recovery, tests and deletion/rollback.
