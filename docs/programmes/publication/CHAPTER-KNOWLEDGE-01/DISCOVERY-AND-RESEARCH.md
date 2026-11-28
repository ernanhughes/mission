# CK-01 — Capability, ownership, and research audit

Date: 2026-11-27  
Scope: source and documentation inspection across Writer, Workbench, Mission Control, AI, Capsule, Worker, ALIVE/FABRIC, Praxis, Inkling qualification, and `C:\books\distillation`. No code, manuscript, metadata, evaluation data, or process state was changed. No model calls or database/account queries were made.

## Findings at a glance

The proposed capability is not absent. Writer already has intended technical-chapter contracts, an Argument domain, MRI observation and alignment, claim/evidence verification, deterministic cruft/complexity/pedagogy analysis, and an append-only knowledge-state ledger. Workbench already has a versioned knowledge graph inspector that imports explicit Writer declarations, source fingerprints, and author decisions. Mission already has a chapter inventory, publication assessments and freshness-aware read models. Capsule has reusable chapter review/improvement process definitions. AI and Praxis have candidate evaluation/knowledge mechanisms; Worker owns execution and economics.

The principal gap is **composition into one chapter editing journey**: the existing Workbench graph imports explicit metadata declarations and chapter sources but not Writer’s MRI findings, knowledge-state events, argument/evidence findings, or publication assessments. It is a separate Design/Knowledge inspector, not the chapter editing view. No single read model currently assembles intended knowledge, observed knowledge, passage/evidence bindings, assessment freshness, and a targeted edit context with one authoritative provenance chain.

## 1. Writer: existing domain capabilities

Source inspection covered `packages/writer-runtime/writer_runtime/domains/argument/`, `mri/`, `knowledge_state/`, `evidence/`, `manuscript_ir/`, and `packages/writer-core/writer_core/analysis/publication_{cruft,complexity,pedagogy}.py`, plus technical metadata schemas and reference docs.

### Intended knowledge

`schemas/technical-chapter-metadata.schema.json` and the Argument-owned technical metadata DTO represent chapter purpose/question/thesis, reader change, concepts and definitions, concept lifecycle/development, arguments and premises, evidence, limitations, and related declarations. The Argument book model builds explicit chapter, concept, question, argument lifecycle, and dependency structures. Stable IDs and declared relationships are available. This is authored intention/contract; a declaration is not proof that the manuscript achieves it.

### Observed knowledge and independent evidence

MRI has technical chapter and passage observation, structured target alignment, optional model observer/reducer/repair paths, and deterministic matchers. The technical MRI profile explicitly compares observed text to declared technical targets; missing and not-assessed targets are gaps, not observations. It retains snapshot and evidence provenance. MRI does not itself make all review decisions or prove external truth.

Writer `knowledge_state` is an append-only, project-scoped event ledger with optimistic revision checks. Typed events cover propositions, explicit reviews, relations, reader milestones, requirements, threads, and references to Evidence records. Source records can include chapter paths/locations, exact excerpts, source/contract hashes, producer/version, and batch identity. Event IDs are immutable; changes append correction/review events. MRI and other producers yield candidate propositions; the MRI producer deliberately does not auto-create review decisions or pedagogical milestones. Evidence links reference Evidence-owned records rather than copying their verdict/warrant. This is durable knowledge history, distinct from Work acceptance and author metadata.

### Deterministic and semantic assessment

- `publication_cruft.py`: deterministic CR01–CR12 classifications and evidence spans. Some taxonomy items require human/model adjudication; detector profiles are not globally calibrated.
- `publication_complexity.py`: deterministic CX01–CX15 measures/observations/candidates with distinct support levels. Candidate signals are not defects; thresholds and false-positive classes remain calibration inputs.
- `publication_pedagogy.py`: PD01–PD16 reconstruction/representation logic. Entries explicitly distinguish deterministic, structural, adjudicated, and blocked support. Some plans can be compiled and freshness-checked. The profiles are not a calibrated reader-comprehension verdict.
- `argument`: explicit metadata-driven graph and deterministic diagnostics. It does not automatically recover all claims/argument relations from text.
- `evidence`: claim extraction and verification surfaces with source-oriented evidence; eligibility and currentness remain evidence-owner responsibilities.
- `manuscript_ir` and `text_structure`: exact spans/roles, snapshots, deterministic segmentation, candidate comparison, and downstream verification hooks.
- Writer `ai.scoring.manuscript`-adjacent consumers have prose rubric evaluation elsewhere in AI/Mission, but a rubric/model score is not a substitute for graph alignment or publication acceptance.

### Writer conclusion

**Sufficient to reuse now:** declarations, argument/dependency structures, MRI observation, evidence pointers and independent verification, revision-aware knowledge ledger, manuscript spans, deterministic finding families, and Worker-owned model execution.  
**Implemented but disconnected:** intention↔observation and the related findings are spread across distinct APIs/stores; Workbench’s graph only imports metadata declarations; Mission does not project these as one chapter knowledge profile.  
**Genuine gaps:** a typed, versioned chapter knowledge projection with source/evaluator dependencies; validated cross-domain identity/freshness joins; selective invalidation rules; and an integrated author interaction that drills from one finding to exact passages/evidence and a governed proposal.

## 2. Workbench: graph and editing experience

Workbench WKD implementation is `src/workbench/knowledge/` with a versioned `workbench.knowledge/1.4` envelope. It defines Goal, Concept, Capability, Chapter, DesignThread, Artifact, Evidence, and Claim nodes; typed directed edges; stable project-scoped IDs; exact source bindings; provenance; separate epistemic/review state; explicit author decisions; currentness/applicability; deterministic canonical snapshots; bounded traversal/import; structural validation; and append-only supersession/revocation history. `GET /api/design/graph` and `GET /api/design/subgraph` serve read-only cached views. Author decisions require the separate opt-in local capability and explicit paired-session confirmation. A graph’s structural `valid` result does not mean a book is good.

The importer reads Markdown chapters and calls Writer for supported technical metadata contracts and metadata identity rechecks. It imports only explicit declarations; it does not infer prose concepts, run MRI, run evidence verification, or mark a concept achieved. It reports source coverage and limitations and can operate offline. Existing `static/design.js` provides a graph inspector with source/relationship details and author records. It is not embedded in the chapter workspace or bound to the selected chapter’s context tray, and it does not currently show Writer’s wider editorial/knowledge-state assessment stack.

The core Workbench chapter flow already includes a book/chapter workspace, explicit context tray admission, local contextual chat, review/proposal workflow, chapter improvement APIs, freshness checks, history and guarded Apply/Undo. Nothing is sent to a model without author action. The graph must be integrated as a read-only knowledge view and selected finding may enter context only through the established tray/admission path.

**Conclusion:** reuse WKD as the first graph viewer and author-decision substrate where its schema applies; do not replace it with Neo4j, a second schema, or a free-form LLM graph. Extend only after a concrete contract gap and independent review.

## 3. Mission Control

`backend/mission_control/publication/` and `/api/publication` already maintain fingerprinted book snapshots, chapter inventory, publication assessments, issue/follow-up references, freshness, gates, and explicit approval records. `BookPublishingPage.tsx` displays book readiness and chapter publication state; it correctly treats unassessed/unknown as not successful and keeps deeper analysis at owning surfaces. Mission’s Writer adapters and Publication service preserve dossier/evidence references.

No Chapter Knowledge Graph import or chapter knowledge assessment projection was identified. Mission should consume a small Writer-owned projection by stable IDs and source/evaluation revisions. It should not re-parse a chapter, compute quality, create concept relationships, or copy all graph contents. A portfolio queue can sort by critical blockers/evidence gaps/staleness only after those authoritative signals exist; do not turn absence or a raw count into a completion percentage.

## 4. Capsule, AI, Worker, Praxis, Inkling, and ALIVE

| System | Existing fit | Gap / boundary |
|---|---|---|
| Capsule | Has reusable `chapter.review` and `chapter.improve_readability` process configs, chapter context, templates/actions, process provenance, and a Worker execution adapter. | No selected Writer knowledge-node/finding/evidence projection is composed into a focused correction capsule. Add contributors/config to existing catalogue after a versioned contract; do not duplicate Capsule context assembly. |
| AI | `ai.scoring` has versioned manuscript dimensions, exact-quote checks and result states; `ai.consolidation.knowledge_builder` creates evidence-linked knowledge objects under authorized namespaces. | These do not equal Writer’s intended/observed chapter graph. Reuse a generic primitive only after a second consumer demonstrates need; Writer remains authority for chapter semantics. |
| Worker | Sole execution/economics owner through Writer’s `runtime.models` facade. WORKER-ECONOMICS-02 E1 fixes missing-as-zero behavior and distinguishes strategy/source limits. | Cross-provider semantics and cache comparability remain unqualified. The current cross-program economic sequence is E2 strategy identity, E3 source-specific receipts, E4 billing/outcome joins, E5 frozen task evaluation, E6 report-only shadow policy. No model routing from CK-01. |
| Praxis | Has governed observation, evidence/applicability, effectiveness comparison, lessons, and proposal mechanisms. | It does not own manuscript meaning, chapter quality, or Writer validation. Consume versioned Writer assessment/outcome references only after an accepted intervention; do not automatically learn/promote prompts or policies. |
| Inkling qualification | Has local model, Pi/Worker and Writer integration experiments with retained operation-specific artifacts. | This discovery did not establish qualified chapter concept alignment or evidence-grounded evaluation. Treat as a candidate local tier; qualify against the exact operation and strategy before production use. |
| ALIVE / FABRIC | Has versioned event/reference contracts and a publication vertical-slice proposal; cross-system event history is its role. | Production FABRIC restrictions remain. No graph payload duplication or event spam. Candidate emitted facts should be meaningful state transitions with stable Writer evidence refs only, after contract reconciliation and separate activation. |

## 5. Research and transfer

1. **Prerequisite annotation.** Alzetta, Torre & Koceva’s PREAP protocol represents textbook concepts and prerequisite relations as a graph, anchors annotations to text, and reports improved agreement/accuracy over its baselines. It is an annotation protocol, not proof that automatic extraction is complete or domain-general. Transfer: define relation semantics and evidence spans and qualify annotator agreement on actual chapters. [Paper](https://link.springer.com/article/10.1007/s10758-023-09682-6)
2. **Argument mining.** Argument-mining work separates argumentative text spans, claims/premises, and support/attack links. Existing tasks and datasets are domain/task specific; extracted structure is not automatically a sound argument. Transfer: retain span/evidence and relation provenance and assess recovery separately from validity. [ACL paper on unified representation](https://aclanthology.org/2022.argmining-1.6/)
3. **Evidence-grounded judging.** RULERS (EMNLP 2026) evaluates fixed rubric operationalization, evidence-grounded judgments, and calibration to human boundaries across its test benchmarks. This supports pinned criteria, traceable evidence, and calibration—not adopting its score or asserting chapter-validity. [ACL Anthology paper](https://aclanthology.org/2026.emnlp-main.566/)
4. **Judge bias.** Studies find position/preference and other biases vary by judge, candidate, and task. Model judgments should be evidence-cited, blind where feasible, repeated where consequential, and compared with human/domain evidence; a precise score can still be biased. [IJCNLP 2025 position-bias study](https://aclanthology.org/2025.ijcnlp-long.18/), [EMNLP 2024 judge-bias study](https://aclanthology.org/2024.emnlp-main.474/)
5. **Incremental computation.** Self-adjusting computation reuses results according to recorded dependency graphs; a build system distinguishes actual from declared dependencies. Transfer: hash canonical inputs and evaluator/config versions, record exact dependency edges, and mark outputs stale on changed/unknown inputs. A chapter-wide hash is safe but coarse; paragraph-local reuse is unsafe unless semantic dependencies are proven. [Adapton, PLDI 2014](https://matthewhammer.org/adapton/), [Bazel dependency model](https://docs.bazel.build/versions/main/build-ref.html)

## 6. Research limitations

The audit was source and documentation inspection, not a live run of Writer/Workbench services and not a verification of all repositories’ current deployed versions. No model assessment was commissioned. The corpus-level claim of approximately 50 books and seven priority books is author-supplied context, not independently inventoried. Worktree state and exact Distillation count are recorded in the acceptance plan.
