# CK-01 — Knowledge assessment and integration design

> **Workflow-driven priority amendment:** the author-directed Mission Chapter
> Editor and prompt-first stage design is recorded in
> [CHAPTER-EDITOR-DIRECTION.md](CHAPTER-EDITOR-DIRECTION.md). CK-02’s actual
> Ch03 qualification and prompt-package evidence are in
> [CK-02-QUALIFICATION.md](CK-02-QUALIFICATION.md). The earlier Workbench-first
> screen sketches below remain a detailed Knowledge-view proposal; they no
> longer set the first user-facing integration order.

## 1. Canonical assessment object

Writer should own the authoritative chapter knowledge assessment. For each assessment run, retain:

- project, chapter, exact manuscript revision/fingerprint, and metadata/MRI/argument/evidence source revisions;
- declared objective and explicit intended concepts/relationships;
- observed concepts, propositions, passages, and relationships with producer/version and exact locators;
- per-item state such as adequate, weak, missing, conflicting, uncertain, stale, not assessed;
- source/evidence references and whether the support is internal, external, executable, or human;
- deterministic measurement/findings separately from semantic judgments;
- evaluator, rubric, prompt/config, strategy identity, and dependency digest;
- freshness and invalidation reasons, coverage, limitations, and independent/author review status.

Do not force all dimensions into one `score`. A chapter-level profile is a projection of typed assessment records, not a new aggregate quality oracle.

### Intended versus observed

Keep declared intent in Writer’s existing technical metadata/Argument contract. Keep observations in MRI and the knowledge-state ledger, with candidate/review status and evidence references. Derive a **comparison view** keyed by explicit stable concept/claim/target IDs. If no trustworthy identity exists, report unresolved identity instead of fuzzy-merging names. The graph view is derived; it cannot rewrite declarations or accept a proposition.

Relation families may be displayed together while retaining distinct namespaces and semantics:

- `REQUIRES` / prerequisite: prior reader knowledge needed to follow a target;
- `TEACHES`, `DEVELOPS`, lifecycle: what the chapter says it will explain and where;
- argument `SUPPORTS`, `CHALLENGES`, `QUALIFIES`: reason-to-claim connections;
- evidence `SUPPORTED_BY`, `VERIFIED_BY`, `CONTRADICTS`: references to authoritative evidence results;
- pedagogy sequence: reader progression/entry-to-exit knowledge, only when declared or assessed under its own contract.

Do not assume similarly named edges from different owners mean the same thing. Every node/edge must show declared/observed/derived status, provenance, binding, freshness, and uncertainty.

## 2. Deterministic-first and incremental evaluation

Create a dependency DAG for assessment artifacts. Canonical identity should include the content of every dependency, not just chapter bytes:

```text
assessment_id = SHA256(canonical({
  chapter_revision, metadata_revision, MRI/argument/evidence revisions,
  deterministic_profile_versions, rubric/evaluator versions,
  strategy/configuration identity, relevant evidence artifact digests
}))
```

Required behavior:

1. Verify inputs and identities; report missing/unreadable inputs as unknown or blocked.
2. Run deterministic validation first: schema and ID checks, dangling/duplicate links, source existence/fingerprints, stale evidence references, unambiguous exact text anchors, declared required concepts, structural/manuscript validation, existing cruft/complexity/pedagogy checks, and executable examples where their configured runner exists.
3. Cache only successful outputs whose canonical dependency digest and tool/profile version still match. Retain the prior result and mark it stale when inputs or evaluator identity change; never mutate historical results.
4. Compute the transitive affected set from explicit dependency edges. Re-run cheap deterministic checks immediately; queue human/model assessment only when a decision requires it and the affected evidence is sufficient.
5. Prefer paragraph/claim-scoped invalidation only after source-span and cross-paragraph dependencies are represented. Until then invalidate at section or chapter scope; conservative recomputation is safer than false reuse.
6. Keep low-cost validation and high-cost assessment as separate operations. No background model call on edit/save; contextual inference needs explicit author action.
7. Expose run state, coverage, freshness, and reused/recomputed reasons in the UI.

Deterministic does not mean cheap or correct. Each rule must have versioned semantics, known limitations, negative controls, and a calibrated status where it makes defect claims. Heuristics stay labeled as signals/candidates.

## 3. Quality profile

Use independent dimensions with their own evidence and status:

| Dimension | Deterministic evidence | Intelligence/human evidence |
|---|---|---|
| Concept/contract coverage | Schema and stable-ID mapping; explicit missing target | Whether the explanation actually teaches the concept |
| Pedagogical progression | Declared prerequisites, sequence constraints, premature terminology signals | Whether reader can follow and transfer the idea; reader study for human claim |
| Argument coherence | Explicit claim/premise graph integrity and link validation | Whether reasoning is valid, complete, properly qualified |
| Evidence and factual support | Source existence, hash, quote/span, experiment receipt status, executable checks | Whether evidence warrants the claim and limitations are honestly framed |
| Structural readability | Existing editing, cruft, complexity, formatting and link checks | Whether structure serves this audience and purpose |
| AI-pattern/craft signals | Existing deterministic pattern detectors | Human/editor confirmation; never equate frequency with low quality |
| Complexity and cognitive load | Existing measurements, term ordering, density, long-distance dependency signals | Whether complexity is necessary and clearly explained |
| Provenance/freshness | Exact fingerprints, producer/evaluator versions, link integrity | Review authority and whether judgment remains valid for this use |

Statuses should be explicit (`adequate`, `weak`, `missing`, `uncertain`, `not assessed`, `stale`). Critical factual/evidence or technical blockers remain blockers regardless of other dimensions. Do not display a weighted average until a decision-specific rubric has been calibrated and accepted; even then retain the unaggregated profile.

## 4. Workbench chapter experience

Reuse the existing book/chapter workspace, knowledge inspector, chat, context tray, chapter improvement, proposal and Apply/Undo. Add a **Knowledge** tab within the selected chapter, not a parallel application.

```text
┌ Distillation / 20 — On-Policy Distillation ─────────────────────────────┐
│ Chapter  | Document | Metadata | MRI | Editorial | Knowledge | History │
├──────────────────────┬──────────────────────┬──────────────────────────┤
│ Chapter intent       │ Knowledge map        │ Selected: Temperature   │
│ objective / reader   │ prerequisite flow    │ status: weak explanation │
│ change               │ claims ↔ reasons     │ evidence: Ch20 §2, §4    │
│ 6 intended concepts  │ evidence references  │ depends on: logits      │
│ 1 unassessed         │ filters: status/type │ assessment: current/ID   │
├──────────────────────┴──────────────────────┴──────────────────────────┤
│ Passage and evidence | Why flagged | Review finding | Add to context  │
│ [open exact section]  [history] [create focused Capsule] [propose edit]│
└────────────────────────────────────────────────────────────────────────┘
```

Interactions: choose node/finding; inspect source passage, declaration, prerequisites, evidence, assessment method and freshness; navigate to exact document location; show stale and missing nodes distinctly; compare before/after projection; add only selected, bounded materials to existing tray; invoke existing contextual chat/capsule process; inspect candidate and deterministic validation; accept/reject through Workbench’s current proposal and author Apply/Undo path. A graph drawing may supplement a searchable accessible list, never replace the list/details. Avoid a mandatory force-directed graph that obscures provenance.

Mobile/narrow layout should stack the detail pane after a selected node while preserving an always-visible status and “open passage” action. No workbench code is authorized by this CK-01 research/design stage.

## 5. Capsule and model-use integration

Use Capsule’s existing chapter context and chapter review/improve processes. Add a versioned Writer knowledge contributor that can select by `project_id`, chapter, exact source revision, finding/node ID, and evidence references. It should return a bounded projection containing: chapter/revision; intended objective; selected observation/finding; relevant passages; direct prerequisites and claims/evidence; current assessments and dependencies; editorial constraints; accepted/rejected corrections with refs; acceptance criteria. Exclude unrelated graph nodes, complete manuscript history, secrets, and unselected private data.

The improvement process is a proposal, not an edit. Capsule compiles context; Worker executes a typed task through the Writer-owned Worker facade; Writer validates domain semantics and evidence; Workbench presents the proposal and retains author control. Existing D-PUB-08 / Worker model ownership remains binding.

Candidate intelligence tiers are per operation, not a permanent model leaderboard:

1. deterministic code for checks and invalidation;
2. Inkling/local intelligence for bounded extraction or classification only after operation-specific qualification;
3. available free configured models only when quality/availability evidence supports use (the free DeepSeek variant is reported unreliable for this task family);
4. economical configured models, including `opencode-go/deepseek-v4.1-flash`, for bounded semantic assessment when authorized;
5. premium model review only for difficult/high-impact questions with a reason;
6. human/editorial judgment for meaning and acceptance.

GPT-6 Luna, Muse Contributor, configured OpenCode models, and Inkling are comparison candidates. Do not call them in CK-01 or presume price, quality, route independence, or privacy. Worker E2 strategy identity and E3 receipt qualification precede comparable economics claims. Every model call requires current task authorization and budget.

## 6. Mission Control projection

Add to existing `/writer`/`BookPublishingPage` only after Writer exposes the authoritative projection. Minimal read-only row fields:

```text
project_id, chapter_id, chapter_revision, assessment_id, assessed_at,
freshness, coverage, critical_blocker_refs, missing_or_weak_node_refs,
evidence_gap_refs, next_action_ref, workbench_deep_link
```

Display Writer’s status and source/evidence IDs; do not persist the graph as Mission truth or calculate quality. Keep every result `unknown`/`not assessed` when no current record exists. Portfolio sort is by explicit blocker/attention status, not arbitrary progress percentages. Link to Workbench for detailed review.

## 7. ALIVE and Praxis

Before any production event, reconcile with FABRIC’s declared vocabulary and its existing Writer/publication proposal. Candidate state transitions only: knowledge projection constructed/updated; deterministic assessment completed; a finding identified; correction proposed/accepted/rejected; assessment invalidated; acceptance gate satisfied. Payload contains stable IDs, revision, status and evidence refs—not graph contents or prose. No production activation is part of CK-01.

Praxis may evaluate whether the interaction/intervention improves outcomes using frozen tasks, independently checked findings, human review effort, regression rates, time, model calls and available cost evidence. It consumes Writer’s task-specific references; it does not own chapter meaning. Do not promote a prompt, model or policy from an unvalidated observation.

## 8. Rejected premature infrastructure

No new graph database/framework, duplicate quality score, new model router, full-book prompt, automatic extraction-as-authority, duplicated capsule compiler, Mission rescoring service, second chapter mutation path, or blanket recalculation scheduler. Implement only the missing joined projection and interaction after a real chapter demonstrates the seam and its exact dependency requirements.
