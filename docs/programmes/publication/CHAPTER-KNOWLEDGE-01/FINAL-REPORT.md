# CHAPTER-KNOWLEDGE-01 — Final discovery and architectural direction

Date: 2026-11-27  
Status: **CK-01 independent review conditionally complete after workflow v1.1 correction. CK-02 component matrix accepted with limits. CK-03 implementation complete; operational activation pending.**  
Programme: PUBLICATION / the knowledge-centred intellectual production studio  
CK-01 changed only Mission Control programme documentation. The subsequent CK-02 implementation adds bounded Capsule attachment/process support and focused tests; it changes no application UI or manuscript. See [CK-02 qualification](CK-02-QUALIFICATION.md).

## Recommendation

The programme already has most of the important building blocks. The bottleneck is now the author experience and the missing joins between authoritative systems. Build the next stage around one real Distillation chapter, reusing Writer’s declarations, observations, evidence, diagnostics and history, and Workbench’s graph inspector and governed editing workflow. Do not create a new graph database, general agent framework, model gateway, or chapter score.

The author has clarified the first user-facing target: a workflow-driven Chapter Editor in Mission Control, with detailed knowledge inspection and governed editing in Workbench. CK-02 froze and qualified deterministic Ch03 results and generated real no-dispatch metadata and research prompt packages. MRI source inspection found that `embed_runtime_used` is not call-level provenance; the historical no-model result remains unknown/blocked. A separate Codex reviewer conditionally accepted CK-01 after the workflow v1.1 dependency correction. The author accepted CK-02's qualified components with limits; missing Evidence/knowledge-state joins and persistent invalidation remain unqualified. See [CK-02Q review and acceptance](CK-02Q-REVIEW-AND-ACCEPTANCE.md).

## Answers to the requested questions

### 1. What do Writer’s knowledge graph, editorial, and knowledge-state domains implement?

Writer has several related but separate authoritative structures:

- Technical metadata and Argument contracts state intended purpose, reader change, concepts/definitions, arguments/premises, evidence and limitations. Argument builds explicit concept, question, argument lifecycle and dependency structures. Those are declarations, not proof of achievement.
- MRI observes manuscript text against those declarations, with source snapshots, target alignment, deterministic matchers and optional model-assisted stages. A missing target is a gap against intent; `NOT_ASSESSED` is not a negative result.
- `knowledge_state` stores append-only, project-isolated propositions, explicit reviews, relations, reader milestones, requirements, threads and references to Evidence-owned records. Events retain source locations, revision hashes, producer/version and batch IDs. MRI producers create reviewable candidates; they do not auto-approve propositions or invent teaching milestones.
- Argument, Evidence, Manuscript IR, text structure, cruft, complexity and pedagogy diagnostics each contribute distinct evidence. Their taxonomies and support levels differ; heuristic observations are not automatically defects, and several profiles remain uncalibrated.

The authoritative knowledge and quality signals are spread across domains. No new canonical “chapter graph” store should replace them.

### 2. How do metadata, MRI, scoring, and knowledge representations relate?

Metadata/Argument provide **intention**. MRI and knowledge-state records provide **observations and reviewable propositions**. Evidence holds external/source warrant; Argument provides authored concept and reasoning structure; existing deterministic publication analyzers report structural/editorial signals. These should meet in a revision-bound comparison view keyed by stable IDs, without merging uncertain identities or rewriting intention.

Scoring is a separate evaluation layer. AI has a versioned manuscript prose rubric with exact-quote validation, while Writer and Mission have other evaluation surfaces. Scores do not substitute for required-concept coverage, evidence validity, technical correctness, MRI alignment, or human acceptance. Keep dimension results and their evidence visible; do not add them into a universal chapter number.

### 3. Which capabilities are already sufficient?

Sufficient to reuse now: chapter intent and metadata schemas; explicit Argument structures; MRI observed alignment and source snapshots; append-only knowledge-state events and review transitions; Evidence references and verification; stable spans and text segmentation; deterministic cruft/complexity/pedagogy checks; Worker-owned model execution; Mission’s fingerprinted publication assessment read model; Workbench’s bounded graph importer/traversal and explicit author-decision surface; Capsule’s chapter review/improvement process definitions.

### 4. Which capabilities are implemented but disconnected?

Workbench already exposes a separate `workbench.knowledge/1.4` inspector, imports Markdown and explicit Writer technical declarations, tracks exact source bindings, and supports governed author decisions. It does not import MRI, Writer knowledge-state, Evidence verdicts, or publication assessment records. Its graph UI is not joined to the active chapter’s context tray and editing journey.

Mission Control already shows chapter inventory, publication state, assessment freshness and evidence-backed gates. It has no chapter knowledge graph projection. Capsule has chapter context and review/improvement processes, but no selected knowledge-node/finding contributor. Writer can produce the domain results, but they are not yet composed into one operational interaction.

### 5. What genuinely needs implementation?

After CK-02 proves the source and identity joins, the likely missing slice is a typed Writer-owned chapter knowledge projection containing intended targets, observed propositions/alignment, related passages, evidence references, deterministic findings, freshness/coverage and evaluator/dependency identities. Then Workbench can present that projection in the selected chapter and route only an author-selected bounded subset through existing context admission. Capsule may add a versioned contributor that reads the selected projection. Mission can later show a small read-only summary by Writer reference.

Do not implement graph storage, generalized inference, model routing, full-history prompt assembly, or another assessment score. A gap must first appear in the single-chapter vertical slice.

### 6. What should remain in Writer and what should become reusable in AI?

Writer keeps chapter concepts, metadata/MRI meaning, evidence and domain claims, assessment findings, source bindings, freshness, validation and author-facing acceptance semantics. AI may own a generic typed extraction/evaluation primitive only if a second real domain consumer needs the same contract and Writer’s domain authority remains intact. Existing AI manuscript scoring and evidence-linked knowledge-builder mechanisms do not currently justify moving Writer’s chapter schema or semantics into AI.

### 7. How should continuous deterministic assessment operate?

First validate source identity and run schema/link/fingerprint checks, existing deterministic Writer analyzers, stable-ID joins, source/evidence freshness, and configured executable checks. Each result’s identity should hash the canonical chapter, metadata, evidence, profile/rubric/evaluator and configuration dependencies. Store dependency edges and immutable output history. If a dependency changes, mark the result stale and recompute affected work; reuse only when every dependency and evaluator version still matches. Until fine-grained dependencies are proven, invalidate conservatively at section/chapter scope. Unknown dependencies must block a fresh claim. Do not issue silent background model calls on save.

This follows incremental-computation principles: reuse is justified by recorded dependencies, not by a same-looking title or chapter hash alone. The cited Adapton work describes dependency-driven recomputation; build systems such as Bazel distinguish declared from actual dependencies. That is a design analogy, not a claim that either system’s algorithm can be copied without qualification. [Adapton](https://matthewhammer.org/adapton/), [Bazel dependency model](https://docs.bazel.build/versions/main/build-ref.html)

### 8. How should intended and observed knowledge be represented?

Keep intent in the existing Writer metadata/Argument contract and observation in MRI/knowledge-state records. Display them side by side and compare by stable ID with states such as adequate, weak, missing, uncertain, conflicting, stale and not assessed. Retain each record’s source, span, producer, revision, confidence/uncertainty, reviewer and evidence refs. Fuzzy matches remain unresolved candidates until reviewed. Changing prose must not silently change the target contract.

### 9. How can Workbench make this immediately useful?

Add a **Knowledge** tab to the selected chapter workspace, reusing the existing graph inspector, chapter navigation, context tray, chat, proposal review and Apply/Undo. Show chapter objective; searchable concept/prerequisite/claim/evidence list; selected item’s passage and locator; supporting references; current assessment/freshness; reason for the finding; and links to history. Provide “open passage,” “add selected context,” “prepare focused Capsule,” and “propose correction.” A graph view can complement an accessible list, not replace the details and provenance. Nothing reaches a model except through an explicit author action.

### 10. How should Mission Control expose results?

Mission should receive a small Writer-owned read-only projection: chapter and revision, assessment ID/date/freshness, coverage, critical blocker references, weak/missing node references, evidence gap references, suggested next action, and Workbench link. Mission must not compute or persist its own chapter score. Unknown/unassessed stays visible; portfolio views prioritize explicit blockers and stale evidence without arbitrary completion percentages.

### 11. How can local and economical models contribute?

Use deterministic computation first. Qualify Inkling for bounded extraction/classification operations on the exact operation and manuscript class before production use. Use configured Worker routes for semantic explanation/alignment only when deterministic checks cannot answer the question. Compare strategies by provider, model, harness/runtime, context, tools, prompt/config, and data policy—not model name alone.

DeepSeek v4.1 Flash (paid/economical configured route) is the current economical review preference in the supplied programme context; the free variant is reported unreliable. GPT-6 Luna, Muse Contributor, other configured OpenCode models and Inkling are candidates, not proven winners. Worker E1 has not qualified cross-provider cache semantics or actual billed economics. The shared ledger records E2 strategy identity, E3 source-specific receipt qualification, E4 billing/outcome joins, E5 frozen-task evaluation, and E6 report-only shadow policy. No inference or routing change was made in CK-01.

### 12. What is the smallest real Distillation acceptance experiment?

Use three provisional representative chapters: Ch03 “The Teacher and the Student” (introductory), Ch20 “On-Policy Distillation” (dense technical), and Ch41 “Four Controlled Distillation Experiments” (experiment/evidence-heavy). First run only Ch03 through existing deterministic metadata/MRI/Argument/Evidence/Workbench paths, freeze exact inputs, and identify the smallest missing join. Then repeat the same contract on Ch20 and Ch41.

Compare existing metadata/MRI (A), A plus current deterministic checks (B), a provenance-bound intended/observed knowledge view (C), and one targeted, author-reviewed correction with affected reassessment (D). Evaluate confirmed defects and false positives, coverage and identity uncertainty, evidence/limitation preservation, technical regressions, invalidation/reuse, human effort, and Worker call/cost evidence where available. Do not call a higher model score an improvement. D’s real model call requires separate bounded authorization; without it, D stops at prepared prompt and is `NOT_RUN`.

The repository at `C:\books\distillation` is on `main` at `f46bc8a`; it currently contains 42 numbered chapter Markdown files and 42 metadata contracts, not the 45 described in the programme brief. Tracked chapter/metadata files had no diff at inspection time, but many untracked experiment/planning files exist. Freeze the precise source/evidence set before baseline. No book files were edited.

### 13. What is the exact next implementation stage?

**CK-03 — Mission Chapter Editor and Workbench Knowledge integration.** The bounded plan is recorded in [CK-03-IMPLEMENTATION-PLAN.md](CK-03-IMPLEMENTATION-PLAN.md), and implementation evidence is recorded in [CK-03-IMPLEMENTATION-AND-ACCEPTANCE.md](CK-03-IMPLEMENTATION-AND-ACCEPTANCE.md). The read-only editor, current Writer observations, source-bound Stephanie handoff, and two Capsule prompt processes are implemented for Distillation Ch03. The running Mission service still needs controlled activation and UI verification. External response import, model inference/submission, manuscript changes, and publication release remain out of scope.

## Research sources and caveats

- PREAP finds textbook-driven concept/prerequisite annotation can improve agreement and alignment in its evaluated settings; it does not prove automatic extraction completeness or domain-general validity. [Springer paper](https://link.springer.com/article/10.1007/s10758-023-09682-6)
- Argument-mining research represents text spans, claims, premises, and support/attack relations; extraction is distinct from argument validity. [ACL paper](https://aclanthology.org/2022.argmining-1.6/)
- RULERS studies fixed rubrics, evidence-grounded judgments, and calibration across its benchmarks; it motivates auditable criteria, not copying its scoring model into Writer. [EMNLP 2026 paper](https://aclanthology.org/2026.emnlp-main.566/)
- Judge position/preference and related biases vary across task/judge settings, supporting independent and human checks for consequential decisions. [IJCNLP 2025 study](https://aclanthology.org/2025.ijcnlp-long.18/), [EMNLP 2024 study](https://aclanthology.org/2024.emnlp-main.474/)

## Verification and review status

CK-01/02 work is documented in the linked stage records. The CK-02Q workflow correction and review disposition changed only Mission programme documents/configuration; no Mission runtime code, UI, Capsule code, or manuscript files were changed in CK-02Q. Workflow YAML and JSON Schema validation passed, all twenty typed dependency identities resolved without cycles, and the Mission diff passed `git diff --check`. No application test suite or long suite was run in CK-02Q because only documentation/configuration changed. The independent Codex source review was read-only and did not reproduce CK-02 package runs; see [CK-01 review status](CK-01-REVIEW-STATUS.md).

See [the charter](CHARTER.md), [capability and research audit](DISCOVERY-AND-RESEARCH.md), [integration design](INTEGRATION-DESIGN.md), [Distillation acceptance plan](DISTILLATION-ACCEPTANCE.md), and [machine-readable evidence](EVIDENCE.json).
