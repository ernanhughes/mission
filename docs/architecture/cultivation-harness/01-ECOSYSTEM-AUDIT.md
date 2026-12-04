# 01 — Ecosystem audit

**Method:** read-only source, repository guidance, existing design documents and retained results. No services/tests/models were run. Commit and working-tree snapshot: [source registry](SOURCE-REGISTRY.md). Current-state observations are limited to inspected source/docs.

## Application inventory

| System (revision) | Responsibility and evidence observed | Participation and maturity |
|---|---|---|
| Mission Control, C:\Projects\mission, 7b49310 | FastAPI/React operator interface; application lifecycle, cultivation, project context, integrations, approvals, workflows and evidence timeline. README; backend/mission_control/workflows/service.py, templates.py, sandbox.py; api/workflows.py, api/integrations.py, worker_runtime.py. | Existing orchestration/control surfaces and H6 Harness area. H6 report says one isolated synthetic Worker execution traversed UI and APIs; operational activation and general effectiveness not established. Working tree heavily dirty; preserve it. |
| Stephanie, C:\Projects\stephanie, bf5d2cf2 | Persistent assistant/memory stores; FastAPI application, Worker execution/chat services (sis/main.py, sis/services/worker_execution.py, worker_chat.py), Mission book tools. | Conversational experience and Worker integration exist. No common ecosystem team contract observed. Feature branch with five modified files; do not edit. |
| Worker, C:\Projects\worker, b588d80 | Gateway/execution runtime; versioned request/result schemas, executor registry (Pi, OpenCode, direct, Work), model route/runtime/usage accounting, Work/Evidence/Verify/Proof packages. src/server/server.ts, src/schema, src/core, src/models, packages. | Strong execution and model governance owner; some status/job results are process-local. Cross-system durable team trace is not universal. |
| Work, C:\Projects\work, 99f555f | Commercial opportunity evidence, buyer/capability qualification, action/outcome records. README and docs/NEXT_CONTRACT.md define reviewed export boundary and no automatic external action. | Domain-owned workflow/ledger. Next producer export remains separate work; do not make Mission or harness the source of Work decisions. |
| Workbench, C:\Projects\workbench, 9fe6386 | Pi JSONL-RPC writing UI, transcript/context/session ledger, proposals and author-controlled apply/undo. docs/contract.md, src/workbench/workflows, src/workbench/knowledge. | Human review boundary. Pi is configured chat-only in documented book use; a proposal is not an edit or verified quality improvement. Dirty workbench.cmd is preserved. |
| Writer, C:\Projects\writer, bd6b6f0f1 | Writing contexts, chapter metadata, deterministic validation/readability/quality reports; docs/architecture/overview.md. | Domain context and evaluation belong here. Mission reads reports and Workbench decisions read-only. No general shared project-understanding API observed in this pass. |
| Next, C:\Projects\next, 4d971f5 | Research/opportunity discovery and evidence store. next/export.py, tests/test_export_contract.py. | Versioned research export exists; Mission can consume read-only snapshots and workflow contracts. Existing DB adapter is compatibility-specific; export is better for frozen experiments. |
| Rein, C:\Projects\rein, 0d37eab | Retrospective integrity and evidence analysis. | Distinct diagnostic/evaluation role; no common invocation contract assumed. Untracked scripts preserved. |
| Check, C:\Projects\check, 1eadfdf | Engineering review/repair, PostgreSQL-owned ledger; isolated repair worktrees; evidence and budget controls in README and src/check. | Mission reads Check ledger and launches bounded CLI; Check alone owns repair state and authority. |
| Inspect, C:\Projects\inspect, b880993 | Read-only Pi repository capability inventory/report (README; report sources). | Descriptive capability discovery, not execution permission. Invocation contract and independent validation are still required. |
| ZeroModel, C:\Projects\zeromodel, 282e921 | Deterministic observations, artifacts, policies, transition/verification outputs. | Suitable evidence substrate for some tasks; not an open-world team brain or autonomous evaluator. |
| ALIVE, C:\Projects\alive, 3e78eb52 | FastAPI + PostgreSQL event log/outbox, WebSocket dashboard, Pi subprocesses, workspaces, governed workflows, memory/experience. docs/ARCHITECTURE.md, docs/ALIVE-02-DESIGN.md, README. | Useful stateful communication/experience patterns. DB event history is durable; ZeroMQ PUB/SUB is only a wake-up path and may lose messages. Experience transfer was demonstrated in a controlled pair with no measured quality advantage. |
| CoCoder, C:\Projects\cocoder, ee56056 | Repository review and findings artifacts; Mission MC09/MC10 contracts identify it as an independent review consumer. | Review can gate a patch. Review status and quality judgment remain domain records. |
| Praxis, C:\Projects\praxis, cc79961 | Harness research/experimentation, bounded state/policy and effectiveness records; docs/research/PRAXIS-WORKER-INTEGRATION.md. | Useful contract/experiment evidence. Prior reports include false-recovery behavior and no general improvement finding; reuse methodology, not an unqualified controller. |
| Improve, C:\Projects\improve, 745d0ca | Improvement experiments and book-related evidence. | Relevant research/evaluation neighbor; no shared production orchestration assumed. |

## Other relevant repositories

- C:\books\harness b27b6a5: target book scaffold, 30 chapter briefs and ten-project plan. README says research/authoring scaffold; chapters are drafts and Gate A pending; no runtime/experiment result is claimed.
- C:\books\pi 2f67603: published Pi Agents manuscript; its AGENTS.md pins technical claims to Pi 1.0.4 installed documentation.
- C:\book-projects\pi-agents 5bc4e63: examples repository, also targets Pi 1.0.4. Distinct from manuscript repo.

## Cross-system shape and gaps

Implemented pathways include Mission approval → Worker execution → deterministic checks → CoCoder review → human decision (MC10/11) and Mission Harness H6 isolated execution with Work Envelope/H3 ledger. Existing domains already own useful state, evidence and governance. This supports composition before replacement.

The principal gap is consistency of identity and semantics across those records: shared objective/episode IDs, actor and authorization provenance, policy/config revision, artifact identity, evaluation independence, freshness, cancellation/recovery and outcomes. Several surfaces are read-only adapters or process-local views. A repository is a registered participant, not automatically a qualified capability provider.

### Unknown

No live health checks, endpoint probes, dependency graph refresh, test runs, model routing, PostgreSQL inspection or current Pi runtime version query occurred. Reports retain their own scope and should not be upgraded into operational claims.

## Follow-up evidence: REIN-UI-03 and AR-06

The later REIN-UI-03 acceptance evidence is recorded in [document 34](34-REIN-AR06-ENGINEERING-INPUTS.md). Its reported 43/43 portfolio observation does not mean 43 repositories were deeply understood: only 6/43 were deeply assessed, 0/43 at current revision, and 0/43 independently verified. Its 545-capability consumer map is a source of reuse evidence; missing observed consumer edges do not prove a capability is unused. Prefer these owned REIN/Inspect records over a duplicate harness registry unless a concrete contract gap is demonstrated.

The later AR-06 evidence also qualifies the original interaction assessment: individual editorial operations can succeed while the Stephanie conversational objective remains incomplete. The observed turn and remaining acceptance gate are retained in the AR-06 reports. Workflow-control explanations remain hypotheses pending a separately authorized trace investigation.
