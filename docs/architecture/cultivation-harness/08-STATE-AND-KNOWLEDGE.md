# 08 — State and knowledge

## Ownership

Do not centralize domain state:

| State | Current owner to preserve | Harness role (proposal) |
|---|---|---|
| Application/process configuration, launch and monitoring | Mission Control | Registry, operator action, health/readiness observation |
| Cross-system objective, approval, decision and trace | Mission workflows/Work Outcome | Link immutable owner records; expose unknowns |
| Work request, execution, model usage and acceptance | Worker | Execute under its route/governance contract; return durable references |
| Manuscript context, quality/readability findings | Writer | Provide revision-pinned findings/reports |
| Author conversation, proposal, apply/undo | Workbench | Human review and edit authority |
| Commercial opportunity and outcomes | Work | Domain ledger and qualification |
| Research findings/experiments | Next | Versioned export and source evidence |
| Persistent assistant conversation and memories | Stephanie | User-directed dialogue; cite or hand off evidence |
| Observation, workspace, event history and experience | ALIVE | Existing owner APIs and source-controlled access |
| Check repair records | Check | Check-only mutation authority |
| Deterministic artifacts and verification | ZeroModel / project-specific verifier | Reference exact artifact and method |

## Project understanding

Mission's PROJECT-INTELLIGENCE.md and Workbench's knowledge projection show an existing path toward machine-readable project understanding, but a coherent operational profile is not established by this static review. Workbench's projection pins source revisions and preserves declaration status; its docs warn that valid structure is not an educational outcome. Treat that as a useful pattern.

Candidate knowledge record: claim, subject/project stable ID, provenance, source location/revision/hash, observed-at/validity interval, epistemic class, confidence only where calibrated, reviewer/decision, supersession/retraction, and dependent conclusions. Keep raw source observation distinct from normalized/inferred claims.

## Storage hypothesis

Prefer owner databases and immutable artifact references. Mission PostgreSQL is a candidate index for cross-system identities/links/decision history only if it can avoid becoming a duplicate source of truth. Graph relationships can be relational references; a graph database is not justified. Event sourcing is not needed for every entity; append-only history is appropriate for consequential transitions and attribution.

## Required semantics

Represent unknown, unavailable, stale, partial, contradictory, revoked and not-evaluated distinctly. Pin evaluations to input revisions. A current profile should show both latest evidence and conflicts; it must not overwrite old claims silently. No embedding or model summary can replace source provenance or author approval.

## Open decisions

Source binding granularity; evidence revocation; who can promote a declaration to verified fact; indexing cadence and privacy; cross-repository stable identity; retention and deletion; whether Mission can safely hold only pointers and derived summaries. Resolve only against a real user workflow.
