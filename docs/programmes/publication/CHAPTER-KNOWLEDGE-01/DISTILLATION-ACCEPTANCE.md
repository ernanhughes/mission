# CK-01 — Distillation acceptance plan

## 1. Canonical source and current state

The inspected canonical candidate is `C:\books\distillation`, a Hugo technical-book repository with manuscript at `content/books/distillation/` and Writer chapter contracts under `metadata/`.

Read-only snapshot on 2026-11-27:

- Git branch `main`, HEAD `f46bc8aae958c7892d5db3c70bead10e3f5ceb6c`.
- 42 numbered `*-chapter.md` files (Chapters 01–42), plus `_index.md`.
- 42 numbered `*-chapter.yaml` metadata contracts (01–42).
- No tracked diff in `content/books/distillation/` or `metadata/` at inspection time.
- The book worktree has numerous untracked experiment, planning, example, and metadata artifacts. They were left untouched. Their relevance to any selected chapter must be reconciled before creating a frozen baseline.

This differs from the programme brief’s 45-chapter figure. Do not treat 45 as the current source count or presume Chapters 43–45 exist. Confirm whether 45 means planned scope, a different edition/path, or a future target before portfolio coverage claims. This discrepancy does not prevent a bounded pilot on current Chapters 01–42.

## 2. Provisional representative set

Select candidates by their declared subject only; this is not a quality finding and none has been semantically assessed in CK-01.

| Candidate | Current title | Intended role in pilot |
|---|---|---|
| `03-chapter.md` | The Teacher and the Student | Conceptually introductory/simple case |
| `20-chapter.md` | On-Policy Distillation | Dense technical case (KL directions, distribution mismatch, gradient surrogates) |
| `41-chapter.md` | Four Controlled Distillation Experiments | Experiment/evidence-intensive case |

At CK-02 baseline freeze, record exact manuscript + metadata hashes, Writer/MRI/Argument/Evidence report IDs and revisions, references/results/scripts/fixtures used, untracked-vs-committed state, existing deterministic findings, and any existing editorial/validation records. If any candidate’s actual content or available evidence does not fit its planned role, document the substitution before evaluation. No source file may be edited to make the test convenient.

## 3. Small acceptance experiment

Freeze each selected chapter and all inputs before assessment. The existing manuscript remains the source of truth; proposed revisions live only as candidates until Workbench Apply/Undo gates.

| Arm | Procedure | Purpose |
|---|---|---|
| A | Existing technical metadata/MRI alignment, Argument diagnostics, knowledge-state events, Evidence checks | Establish current declared/observed baseline and gaps |
| B | A + existing deterministic cruft, complexity, pedagogy, schema/link/span/evidence checks | Determine incremental value and false-positive burden of current deterministic stack |
| C | A/B projected into a provenance-bound intended/observed Chapter Knowledge view with explicit concept/prerequisite/argument/evidence relations | Assess whether the joined view reveals actionable weaknesses that A/B do not surface clearly |
| D | On one selected weak concept, prepare a focused Capsule, create one reviewable candidate through Worker only after separate model/budget authorization, review it independently, run deterministic checks and affected semantic assessment, and keep/decline it through author-controlled Workbench workflow | Test a real targeted editing loop and preservation |

No arm may use the same generating model as its sole reviewer. Model-generated review is still model judgment. Human/editorial review is required for final meaning and acceptability. If inference authorization is not available, stop at prompt preparation and report D as `NOT_RUN`—do not substitute a live call.

## 4. Evaluation measures

- Concepts/relationships: precision and recall against an independently prepared annotation for the deliberately small pilot, plus agreement and unresolved identity count.
- Findings: confirmed defects, false positives, missed seeded/known defects, severity, exact quote/span validity, source/evaluator provenance, and cost to resolve.
- Pedagogy/argument/evidence: missing prerequisites; unsupported, disconnected, or misqualified claims; evidence freshness; dependent concept order; counterevidence and limitation preservation.
- Proposed correction: targeted scope, retained accepted concepts/claims/evidence, introduced/removed/changed claims, technical/example regression results, stale-result behavior, and human review effort.
- Operation: time, Worker strategy identity, calls, per-counter usage coverage and cost evidence; unknown costs remain unknown. Do not compare token/cost values cross-provider until Worker E3 and the relevant source semantics qualify them.
- Reuse: unchanged assessment dependencies should be reused; changed dependencies should invalidate every affected result and retain prior history. Any uncertain dependency must produce conservative invalidation or unknown freshness.

Include negative controls: a concept omitted from prose but left in declared intent; an attractive model summary that invents coverage; a broken evidence link; a changed metadata contract with unchanged manuscript; a changed passage that affects a related conclusion; and a lexical-preserving edit that changes a limitation or certainty. The exact controls should be pre-registered after frozen source inspection.

## 5. Acceptance gates

1. Baseline hashes and all source/strategy/evaluator identities are recorded; no source mutation occurred before freeze.
2. The projection preserves intention separately from observation and never promotes an MRI/model candidate without explicit review.
3. Every displayed finding resolves to a current exact passage/source/evidence identity or is marked stale/unknown.
4. Deterministic checks reproduce from frozen inputs; unknown/unavailable source is not treated as pass.
5. Incremental invalidation has tests for all declared dependency types and negative controls; no reuse occurs when identity is unknown.
6. A correction is considered an improvement only if independently confirmed, deterministic regressions do not increase, evidence/limitations/epistemic strength are preserved or explicitly corrected, and the author accepts it.
7. Mission projection, if included, references Writer evidence and performs no local scoring.
8. No weighted composite, automatic model/prompt promotion, production event activation, broad rollout, or book publication approval is inferred from the pilot.

## 6. Exact next action

**CK-02 — Freeze and qualify a single-chapter deterministic vertical slice.** Start with Ch03 (simple) using existing metadata, MRI, Argument, Evidence, Workbench graph, and deterministic publication findings; do not yet run a model or edit the manuscript. Record the current actual outputs and identify the smallest missing contract for intention-vs-observation alignment. Then repeat the same contract on Ch20 and Ch41 only if the first slice preserves provenance and the data/evidence inputs can be frozen. A separate CK-03 implementation can integrate the accepted projection into the Workbench Knowledge tab. This sequence tests the real interaction early and avoids building a second graph system.

Before a first user-facing implementation stage, satisfy PUBLICATION’s independent review gate for this CK-01 scope and Workbench’s applicable milestone review rules. For the model-assisted D arm, obtain a separate bounded inference budget and strategy-specific authorization; this is not a question needed to start deterministic CK-02.
