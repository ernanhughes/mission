# Chapter Knowledge — Charter

**Programme:** PUBLICATION / CHAPTER-KNOWLEDGE-01 (CK-01)  
**Status:** CK-01 independent review conditionally complete after workflow v1.1 correction. CK-02 qualified components accepted with limits. CK-03 implementation complete; operational activation pending.  
**Priority:** principal practical workstream for the intellectual production studio  
**Owner of chapter meaning:** Writer

## Purpose

Build a working intellectual production studio that makes the state of a real chapter inspectable and supports a targeted, governed improvement. The first use case is technical-book editing. The aim is not to generate more manuscript volume; it is to understand, evaluate, improve, and retain evidence about the work.

The first user-visible success is a workflow-driven **Chapter Editor in Mission Control’s existing Books/publication area**. An author opens a chapter and sees the configured work, actual results, evidence, freshness, and available next actions. Detailed knowledge-map inspection and governed editorial changes continue through Workbench’s existing Knowledge and proposal/Apply surfaces. The same workflow remains useful as execution moves from human-operated prompts to qualified Worker execution.

## Chapter knowledge representation

“Chapter Knowledge” is a coordinated view over four questions, not a mandate to create four graph stores:

1. **Concept:** What knowledge and terms are present or intended?
2. **Pedagogy:** What does the reader need first, and what should they be able to understand afterward?
3. **Argument:** Which claims, reasons, qualifications, and conclusions connect?
4. **Evidence:** What source or executable result warrants each factual claim?

The representation distinguishes **intention** from **observation**. Writer metadata and technical contracts declare intent. MRI and the knowledge-state domain contain observations and reviewable propositions. An observed graph cannot silently rewrite the declared objectives. Only an explicit editorial decision may revise intent, with history retained.

## Permanent operating principles

- Deterministic checks run first and incrementally when their complete dependencies are known.
- A detector observation is not automatically a defect. Preserve confidence, evidence, calibration status, scope, and uncertainty.
- An absent source or counter is unknown, not zero and not success.
- Graph coverage, structural validity, a model score, and a successful execution are not chapter-quality verdicts.
- Assessments cite exact source revisions and evaluator/rubric/configuration identities. Changed dependencies stale only what actually depends on them; unknown dependencies prevent a freshness claim.
- Models may propose extraction, explanation, or correction. Writer validation, evidence, author decisions, and publication gates retain their authority.
- No single composite chapter score. Present an evidence-backed profile; critical defects remain visible independently of averages.
- Use Writer, Workbench, Capsule, Worker, Mission Control, ALIVE, and Praxis at their existing boundaries. Do not add an app, graph framework, model router, duplicate evidence ledger, or automatic manuscript mutation path.
- ALIVE event production, paid inference, private account access, publication changes, and manuscript mutation remain separately governed by existing policy.

## Ownership direction to verify and retain

| Concern | Owner |
|---|---|
| Chapter objectives, metadata/MRI semantics, evidence, quality findings, knowledge-state history, validation | Writer |
| Reusable typed assessment primitives only where a second real consumer proves reuse | AI |
| Selection and assembly of task-specific context | Capsule |
| Provider execution, route policy, usage, and economics | Worker through Writer’s Worker-owned facade |
| Author’s detailed chapter inspection, contextual chat, proposal review, Apply/Undo | Workbench |
| Chapter workflow presentation, coordination, status, evidence navigation, and Workbench links | Mission Control |
| Cross-application operational events and stable evidence references | ALIVE / FABRIC |
| Governed effectiveness, calibration, and strategy comparison | Praxis |
| Local model candidate qualification for bounded tasks | Inkling qualification programme |

These ownership assignments are a source-checked direction, not authorization to move existing domain code.

## In scope for CK-01

Read-only architecture discovery, research synthesis, source-path inventory, exact current Distillation inventory, the workflow-driven Chapter Editor design amendment, and a bounded acceptance plan. CK-01 acceptance still requires an independent review and recorded dispositions.

## CK-02 execution boundary

CK-02 qualifies the frozen Ch03 source, existing deterministic Writer outputs,
Capsule metadata/research prompt preparation, and dependency identities. It
does not build the Mission interface, run an external model, mutate manuscript
or metadata, import an external response, or activate production FABRIC. The
execution report records the one MRI provenance ambiguity and remaining
Writer/Evidence/Workbench joins explicitly.

## Programme artifacts

- [Discovery and research](DISCOVERY-AND-RESEARCH.md)
- [Chapter Editor direction](CHAPTER-EDITOR-DIRECTION.md)
- [CK-02 Ch03 qualification](CK-02-QUALIFICATION.md)
- [CK-02Q review and component acceptance](CK-02Q-REVIEW-AND-ACCEPTANCE.md)
- [CK-03 bounded implementation plan](CK-03-IMPLEMENTATION-PLAN.md)
- [CK-01 review status](CK-01-REVIEW-STATUS.md)
- [Proposed workflow definition](workflow/technical_chapter_v1.yaml)
- [Workflow JSON Schema](workflow/technical_chapter_v1.schema.json)

## Out of scope

New graph/database schema, new model calls, book-wide extraction, edits to Distillation or another manuscript, paid inference, automatic rerouting, model promotion, broad repository cleanup, production FABRIC activation, and commit/push.

## Evidence/status vocabulary

Use `CURRENT`, `STALE`, `PARTIAL`, `UNKNOWN`, `BLOCKED`, `NOT_ASSESSED`, `NOT_RUN`, `PROPOSED`, `ACCEPTED`, and `REJECTED` only according to the owning contract. Each claim displayed to an author should have a stable finding/assessment reference, source revision, evidence locator, and evaluation identity where relevant.
