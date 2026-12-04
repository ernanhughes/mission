# 04 — Cultivation model

## Working definition

**Cultivation (hypothesis):** a governed cycle that maintains or develops a valued asset toward an explicit desired state, using observations and evidence to choose bounded actions, evaluate outcomes and preserve what was learned. It includes deliberate non-action when the asset is complete, stable or evidence does not justify intervention.

This differs from automation (rule execution), workflow orchestration (coordination without necessarily evaluating improvement), task completion (closing work without transferable evidence), and continuous modification (not required; stability is valid).

## Candidate relationship

Asset identity and owner → observed state + versioned evidence → compare with goal and stop criteria → authorized capability execution, human hold, or no-action decision → outcome artifact → named evaluation → owner decision/transition → retained knowledge.

This is a logical relationship, not a central data schema. Keep asset, project and application state in current authorities.

## Candidate invariants

- Identity is stable and explicit; display names are not keys.
- Desired state and criteria are authored/approved outside the executor.
- Observations carry source/revision/time and uncertainty.
- A proposal is not authority; execution acceptance is not independent evaluation.
- Transitions are owned by the application that owns the state.
- Unknown, stale, not evaluated and failed never collapse to zero or success.
- Failed/incomplete attempts retain useful artifacts and pessimistic resource reservation.
- Learning claims require comparison; retrieval alone is not improvement.
- Assets may be completed, archived, intentionally stable or excluded from further work.

## Existing mappings

Mission Cultivation already models goals, milestones, measurements, sources, evidence and lifecycle for tracked books/projects. Mission workflows model bounded objectives and decisions. Worker models work obligations, execution and acceptance. ALIVE has observations, investigations, goals, events and experience. Writer/Workbench preserve manuscript review and author decisions. These are overlapping but domain-specific projections, not one accepted cultivation ontology.

## Open model questions

Which distinctions need cross-application semantics? Should cultivation be a reporting vocabulary over existing records rather than a runtime abstraction? What is the smallest durable cross-system episode record? Who may approve desired-state changes? How to represent contradictory, stale or revoked evidence?
