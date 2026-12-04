# 17 — HARNESS-01 architecture qualification

**Status:** architecture direction conditionally qualified; no implementation authorization in this report.
**Basis:** source/docs read at revisions in SOURCE-REGISTRY and the HARNESS-01 status snapshot below. No services/tests/models/inference were run.

## Executive decision

**CONDITIONAL GO** for a bounded HARNESS-02 book-cultivation implementation commission, provided the preflight gates below are met. Do not build a new service, universal event bus, second agent runtime, global memory store or all-ecosystem capability catalogue.

The revised five-layer view is useful as a logical organization of responsibilities, not a deployment diagram:

1. **Purpose and direction:** human intent, project goals, priorities and desired outcomes. Mission already has goals, Work Outcome and project surfaces; domain systems also hold objectives. There is no single accepted strategy authority.
2. **Project understanding:** versioned claims about identity, purpose, capabilities, state, constraints, relationships, quality, history and evidence. Mission PROJECT-INTELLIGENCE, repo guidance and Workbench’s versioned knowledge projection are existing ingredients; one operational cross-project contract is not established.
3. **Team coordination:** participant selection, task context, delegation, hand-off, trace, evaluation and shared learning. Mission workflows/H6 and ALIVE workflows have parts of this; a common intelligent-team participation contract is missing.
4. **Governed execution:** Pi session/tool execution; Worker executor/model routes/usage/Work lifecycle; Mission authorization and oversight. Keep these separate. “Executing intelligent work” already has substantial implementations; this programme’s primary gap is “organising intelligence” across owner boundaries.
5. **Application capabilities:** Writer, Next, Rein, Check, Work, Inspect, ZeroModel, ALIVE, Workbench and others retain their specialist domain state and actions.

The harness is best treated as a **logical subsystem implemented as contracts and thin adapters in existing systems**, with Mission as coordination/visibility and Worker as a governed execution edge where its contract fits. No evidence currently justifies a new shared service or repository.

## Preserve and reuse: qualification matrix

| Capability | Evidence/status | Reuse decision |
|---|---|---|
| Mission goals, projects, Work Outcome, envelopes, action approvals and workflow trace | Source plus prior focused tests/reports; current Mission tree is dirty and has new CHECK-05 commit 56a94e6 | Reuse, revalidate exact interfaces in H02; do not make a competing ledger. |
| Worker request/result, executor/strategy catalogue, route policy, usage, Work/Evidence/Verify/Proof | Source and prior test/live reports; prior H3 local-model task failed evaluation; H6 used scripted zero-inference provider | Reuse runtime/route governance. H6 catalogue availability is not model qualification. |
| Pi agent/session/runtime primitives | Worker Pi executor/provider adapters; Workbench JSONL-RPC; ALIVE subprocess. Pi book/examples pin 1.0.4 | Reuse selected engine surface; pin current runtime and distinguish agent execution from ecosystem coordination. |
| Writer context, chapter reports and findings | Versioned CLI/read model and Mission adapter; source fingerprints and NOT_RUN/CURRENT/STALE/PARTIAL/ERROR states | Writer remains editorial evidence owner. A specific current Harness-book chapter report was not found in inspected Writer registry/artifacts. |
| Workbench author conversation, proposals, review and apply/undo | Source/docs and append-only author-action records | Reuse as human review/write authority. Do not use Workbench’s current Pi execution for model work unless separately routed/governed through Worker. |
| Mission Living Book and Writer/Workbench decision queue | Existing Mission routes/pages and read-only reports/links | Reuse navigation and view; manuscript source remains owner-controlled. |
| ALIVE persistence, event history/outbox, workspace source controls | Source/docs; DB log is durable; PUB/SUB notifications can be lost; prior experience-transfer pair had equal 29/30 outcomes | Reuse bounded retrieval/evidence APIs if useful; do not rely on notification transport as durable queue or claim proven learning benefit. |
| Check/CoCoder/Praxis/ZeroModel evaluation | Separate owners and evidence records; prior Praxis false-recovery finding and bounded/no-effectiveness conclusions | Call only a named evaluator appropriate to the task. Avoid synthetic “team consensus.” |
| Cross-system identity/policy/evidence lineage | Mission envelope + operation ID correlation exists in H6; Worker episode link is caller-supplied/unverified; raw Worker results may be process-local | Adapt/reference owner records; durability and semantic crosswalk are the main missing seam. |

### Prior HARNESS-EVOLUTION status

- H0/H1 discovery and research were owner-accepted.
- H2/H3 were accepted for bounded architecture and deterministic offline lane; H3Q independently accepted that bounded lane only.
- H4 and H5 were accepted only within qualified scopes and with remaining evidence limits.
- H6 was owner-accepted for **isolated synthetic integration only**: scripted provider, zero inference, no answer quality/effectiveness, no operational activation; raw Worker results can be process-local and actor identity was not authenticated.
- H7 and later implementation remained unauthorized in the prior programme. The present user commission authorizes this HARNESS-01 qualification and preparation, not operation or application source implementation.

Reuse H0/H1 capability and ownership inventories, H2 contract analysis, H6 Harness UI/Work Envelope/correlation, MC10/11 workflow contracts, and the Writer/Workbench read-model boundaries. Do not carry forward the unqualified H4 historical comparison bundles, local model quality result, general recovery controller claims, or H6 fixture outcome as operational evidence.

## Proposed team roles: facts versus proposals

| Participant | Existing contribution evidenced | Proposed team role to qualify |
|---|---|---|
| Mission Control | Project/app registry, workflow and approval/evidence surfaces | Objective coordination, scoped authorization, trace and operator oversight |
| Stephanie | Persistent assistant and Worker/Mission-specific integrations | User-facing conversation, continuity and explicit hand-off; not default policy authority |
| Next | Research/opportunity discovery and versioned export | Identify candidate work and supply dated evidence |
| Inspect | Read-only capability inventory | Describe system capabilities; discovery never grants invocation permission |
| Work | Commercial evidence, qualification, plans and outcomes | Evaluate commercial opportunities; not generic software execution |
| Worker | Governed model/runtime/execution routes, Work lifecycle, usage artifacts | Execute authorized bounded work and expose observed resource/provenance |
| Check | Engineering review/isolated repair and its own ledger | Detect/triage defects; Check alone owns repair records and repair authority |
| Rein | Retrospective integrity and failure analysis | Investigate why a failure occurred and preserve causal evidence |
| Writer | Book context, metadata, deterministic editorial reports/findings | Provide manuscript domain context and named editorial evidence |
| ZeroModel | Deterministic observations/artifacts/verification | Provide deterministic representations or checks where its contract fits |
| Workbench | Pi writing surface, proposals and author apply/undo | Human inspection and explicit author intervention |
| ALIVE | Persistent workspace, event history/outbox, approved-source workflows and experience | Candidate communication/history substrate; its exact event contract must be selected per use |
| Pi | Agent runtime, sessions, tools and extension surface | Programmable intelligent execution under host/Worker policy |

These are role proposals to test; no app receives new responsibilities, access or permissions from this table.

## Specific architectural qualification

The five-layer model resolves the commission/earlier H0-H6 tension without collapsing responsibilities. The purpose layer chooses and explains work; project understanding supplies versioned evidence; team coordination selects participants and passes minimum context; governed execution invokes capabilities; application owners perform and evaluate domain operations. Agent execution (Pi), deterministic capability execution (application APIs/CLI) and ecosystem coordination (Mission) are distinct.

Mission H6 already implements strategy selection, Work Envelope authorization, bounded launch and correlation for a model-only Worker request. It does **not** presently carry a chapter passage/context into that H6 launch, and its output cap is 2,048 tokens. Writer/Workbench already have chapter-scoped report, proposal and author decision concepts. Therefore do not force the book workflow through H6 unchanged. HARNESS-02 must select a Worker route that supports a bounded passage proposal in an isolated candidate workspace, or stop and return to owner for a revised path. No direct provider call or local Ollama fallback.

## Decisions and gates

1. **Architecture:** CONDITIONAL GO — federated contracts/thin adapters over current owners.
2. **Pi/Worker/Mission boundary:** CONDITIONAL GO — reasonable hypothesis; verify Worker task/route contract and context semantics before launch.
3. **Project understanding:** CONDITIONAL GO — candidate contract defined in 18; test three profiles, do not claim current project self-modeling exists.
4. **Team participation:** CONDITIONAL GO — define one bounded task envelope and participant capability descriptor; no blanket access.
5. **First slice:** CONDITIONAL GO — choose one Harness-book chapter and one existing Writer finding only after frozen report and exact source revision are gathered.
6. **Mission interaction:** CONDITIONAL GO — extend current Harness/Living Book/Writer views; no separate dashboard.
7. **Evaluation baseline:** HOLD until current source hash, Writer report and Worker route/cost/data preflight are collected. These live/budgeted actions are HARNESS-02 prerequisites, not done here.
8. **Book integration:** CONDITIONAL GO — keep a learning record external to manuscript; preserve 30-chapter structure and epistemic categories.
9. **HARNESS-02 readiness:** CONDITIONAL GO — commission is concrete, but execution gates remain open.

## Stage snapshot: consistent status collection

At HARNESS-01 start, the same command convention was used for every listed repository: current HEAD, branch, and count from git status --porcelain --untracked-files=all.

| Repository | HEAD | Branch | Dirty entries |
|---|---:|---|---:|
| C:\Projects\mission | 56a94e6 | main | 150 |
| C:\Projects\stephanie | bf5d2cf2 | codex/ar06-loop-live-qualification | 5 |
| C:\Projects\worker | b588d80 | main | 0 |
| C:\Projects\work | 99f555f | main | 0 |
| C:\Projects\workbench | 9fe6386 | main | 1 |
| C:\Projects\writer | bd6b6f0f1 | main | 0 |
| C:\Projects\next | 4d971f5 | main | 0 |
| C:\Projects\rein | 0d37eab | main | 1 |
| C:\Projects\check | 306a42b | main | 0 |
| C:\Projects\inspect | b880993 | main | 0 |
| C:\Projects\zeromodel | 282e921 | main | 0 |
| C:\Projects\alive | 3e78eb52 | main | 0 |
| C:\Projects\cocoder | ee56056 | main | 0 |
| C:\Projects\praxis | cc79961 | main | 0 |
| C:\Projects\improve | 745d0ca | main | 0 |
| C:\books\harness | b27b6a5 | main | 0 |
| C:\books\pi | 2f67603 | main | 0 |
| C:\book-projects\pi-agents | 5bc4e63 | main | 0 |

Mission and Check advanced from the earlier HARNESS-00 snapshot before this commission began. The Mission update is CHECK-05 at 56a94e6; Check is 306a42b. This report uses these newer revisions. HARNESS-00’s 21 files remain untracked at stage start and are preserved.

## Independent challenge

No separate reviewer has assessed this HARNESS-01 package. The requested independent architectural review remains **PENDING**; the author’s qualification is not independent acceptance. See 22-INDEPENDENT-REVIEW.md.
