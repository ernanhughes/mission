# Chapter Editor — workflow-driven direction

**Status:** author-directed design amendment; not a live Mission Control feature  
**Applies to:** PUBLICATION / CK-01…CK-08  
**Initial pilot:** Distillation, Chapter 03 — The Teacher and the Student

## Product objective

Mission Control’s existing Books and publication area should gain a **Chapter
Editor** view that shows the work required for one chapter, what has actually
run, what evidence supports each result, what is stale, and what can happen
next. The configuration defines the workflow and available modes; the view
renders the configured stages rather than hardcoding a separate button for
each operation.

The initial experience is human-operated. Deterministic operations use existing
owner-system capabilities. Intelligent operations first prepare a complete,
revision-bound Capsule prompt package for external execution. Later, qualified
stages may use Worker-assisted or automatic execution under their own approval
and acceptance policy. Prompt preparation is not execution, acceptance, or
completion.

## Configuration and runtime boundary

- A versioned workflow definition describes stage identity, title, available
  modes, declared inputs, dependencies, capability/process reference,
  invalidation dependencies, acceptance contract, and unavailable reason.
- Hydra/OmegaConf composes trusted, registered configuration groups. It is a
  configuration composer, not a workflow engine.
- The existing qualified workflow/process runtime owns execution and
  dependency state. Mission renders its registered stage definitions and
  authoritative outcomes; it does not execute YAML code or arbitrary actions.
- Stage actions resolve only to an allowlisted Writer/Workbench/Capsule/Worker
  capability or an explicitly disabled/unavailable reference. No `target`,
  shell, Python, interpolation, or executable YAML is allowed.
- Mission owns workflow presentation, coordination, evidence navigation, and
  Workbench links. Writer remains authoritative for chapter meaning,
  assessments, validation, and metadata. Capsule compiles bounded context.
  Worker executes model work and owns routing/economics. Workbench remains the
  only governed manuscript proposal/Apply/Undo path.

## Execution modes

The stage declares its allowed subset of `Deterministic`, `Prompt`, `Manual`,
`Assisted`, and `Automatic`. A mode is not available merely because it appears
in this list. It requires a registered capability, explicit authorization,
and its own acceptance conditions. CK-02 does not invoke a model. Manual
external execution remains author-controlled; Mission must not automate
ChatGPT browser interactions.

## Candidate technical-book stages

The author’s twenty operations are a candidate technical-book workflow, not a
universal, accepted process. Exact names, contracts, dependencies, and
available modes must be reconciled against owner-system APIs before a stage is
rendered as actionable.

| # | Stage | Initial mode | Current qualification from CK-02 |
|---:|---|---|---|
| 1 | Chapter integrity and standard format | Unavailable | No unified chapter-integrity action registered in Mission. A valid frozen chapter snapshot is an input, not a substitute integrity verdict. |
| 2 | Metadata generation or validation | Prompt / Deterministic, separate operations | Writer validation passed on Ch03; Capsule metadata prompt package generated and digest-checked. These produce distinct validation and prompt-package results. |
| 3 | MRI alignment | Blocked for no-model qualification | Source inspection found `embed_runtime_used` is not call-level provenance; retain the historical result as unknown/blocked for no-model acceptance. |
| 4 | AI writing-pattern detection | Deterministic | Writer’s pattern service ran read-only with no model, embedding, cache, or write. Matches are signals, not defects. |
| 5 | Research discovery | Prompt | Capsule research prompt package generated with the actual chapter and metadata attachment. Research itself is not performed. |
| 6 | Research verification | Deterministic + review | No joined source-verification result qualified in CK-02. |
| 7 | Strengthen chapter | Prompt | No research-aware strengthening process qualified. Existing readability improvement is narrower and must not be advertised as equivalent. |
| 8 | Post-strengthening evaluation | Prompt | No integrated stage result qualified. |
| 9 | Chapter knowledge graph | Existing graph capability | Workbench’s declaration graph exists; no joined Ch03 Writer/MRI/Evidence projection qualified. |
| 10 | Knowledge-gap assessment | Assisted / Prompt | Requires the joined, revision-bound Writer projection. |
| 11 | Argument and prerequisite assessment | Deterministic + Prompt | Writer metadata exposes authored declarations; chapter-level joined assessment is not qualified. |
| 12 | Evidence and claim verification | Existing capability + review | Metadata contains evidence declarations; current Evidence verdicts were not joined into the pilot. |
| 13 | Cruft detection | Deterministic | Writer Ch03 run completed with zero candidate findings, two preserved-honesty records, and seven needs-evidence records. |
| 14 | Cognitive complexity | Deterministic + review | Writer Ch03 run completed with 59 findings/signals; these are observations/candidates, not accepted defects. |
| 15 | Diagram and example effectiveness | Deterministic + Prompt | No joined stage qualified. |
| 16 | Targeted editorial corrections | Prompt | Must use Workbench proposal/Apply/Undo; no correction was proposed or applied in CK-02. |
| 17 | Semantic preservation | Existing validation + review | No candidate transformation exists in CK-02, so this is not run. |
| 18 | Technical and executable validation | Deterministic + review | No chapter-wide technical validation adapter qualified in CK-02. |
| 19 | Independent final editorial assessment | Prompt | Not run. A generator cannot be its only reviewer. |
| 20 | Author acceptance | Manual | Must remain an explicit author decision. |

The initial Chapter Editor should expose only actions that CK-02 and the
applicable review gate qualify. Other stages may be shown as disabled or
unavailable with a specific reason. Do not display illustrative statuses as
live assessment state.

### Typed prerequisites and operation mapping

Workflow v1.1 keeps the twenty stable stage IDs and separates `inputs`,
`execution`, `validation`, `review`, and `author_acceptance` prerequisites.
Independent read-only operations require the exact frozen source inputs and
their own registered capability; they do not depend on a comprehensive
`chapter_integrity` execution. Genuine downstream review/acceptance gates stay
hard prerequisites. Metadata validation and metadata prompt preparation are
separate operation contracts under stage `metadata`. A capability reference or
Capsule process ID is display-only until its Mission adapter is explicitly
registered and verified; the v1.1 YAML currently marks every operation
non-actionable.

## Stage state and freshness

Keep execution, validation, acceptance, and freshness separate. Candidate
labels include `NOT_ASSESSED`, `READY`, `BLOCKED`, `PROMPT_PREPARED`,
`AWAITING_EXTERNAL_RESPONSE`, `RESPONSE_IMPORTED`, `RUNNING`, `FAILED`,
`VALIDATION_FAILED`, `AWAITING_REVIEW`, `ACCEPTED_CURRENT`, `STALE`, and
`UNKNOWN`. A generated prompt is not a completed stage. A successful process is
not domain acceptance. A stale result remains in history and cannot be shown as
current.

Each result binds to exact chapter and metadata revisions, relevant evidence
references, evaluator/rubric/process identity, resolved workflow configuration
digest, template digest, and any other declared input. Until fine-grained
dependencies are qualified, invalidate conservatively at chapter scope.
Unknown dependencies block a currentness claim. Cheap deterministic checks
may run only where the existing application lifecycle safely supports it; no
model inference runs automatically on save.

## Prompt packages and response import

Capsule prompt packages must contain the self-contained rendered prompt,
resolved process/configuration digest, Jinja template identity and digest,
exact attachment references/revisions/digests, expected output contract,
chapter revision, and acceptance rules. Credentials and environment secrets
are excluded. Manual packages declare external dispatch `not_dispatched` and
leave model/provider identity, usage, and billing unknown.

An imported response binds to its originating package and retains the raw
response and digest, reported provider/model only when supplied, validation
result, review state, and author decision. A stale chapter revision is rejected
or visibly marked stale. Validation failure does not discard the response.
Imported output remains a candidate and is never automatically applied.

## Sequence and gates

- **CK-01:** preserve the existing discovery, add this workflow-driven
  Chapter Editor direction, and complete independent architecture review.
  Review is now conditionally complete after the v1.1 dependency correction;
  the independent review is not an author-facing UI feature.
- **CK-02:** qualify frozen Ch03 deterministic inputs, current Writer outputs,
  prompt preparation, digests, and dependency behavior without manuscript
  mutation or external/model execution. Record exact missing adapters.
- **CK-03:** after CK-01 review disposition and explicit CK-02 contract acceptance,
  build the smallest useful Chapter Editor in the existing Mission publication
  interface and connect Workbench’s Knowledge view. Start with only qualified
  actions and current evidence-backed states.
- **CK-04:** complete the prompt/result lifecycle: external response import,
  validation, review, and research-aware targeted correction through the
  existing Workbench approval path.
- **CK-05:** complete revision-aware Mission projection and workflow status,
  retaining Writer authority and linking detailed graph work to Workbench.
- **CK-06…CK-08:** accept the real Distillation chapter journey, replicate to
  seven priority books, then broaden only after repeatability and independent
  evaluation.

No new application, graph database, workflow engine, Capsule compiler, model
router, Writer analysis lane, manuscript mutation path, or FABRIC production
activation is introduced by this design.
