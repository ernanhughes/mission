# HARNESS-02 — Minimum working book-cultivation slice

**Draft implementation commission. Owner decision required before implementation.** It is the proposed outcome of HARNESS-01, not current authorization to modify source repositories or manuscript.

## Objective

Demonstrate one real cross-application team workflow on one Harness Engineering From First Principles chapter finding. Produce a bounded candidate, independently evaluate it, present the outcome through Mission, and preserve author control and an evidence-linked learning record.

## Repositories and initial scope

- Mission Control C:\Projects\mission: coordination/authorization/trace/UI; current H6/Work Envelope code is reusable but its model-only objective request does not carry chapter context.
- Worker C:\Projects\worker: governed model route and bounded execution. Prefer existing opencode-work contract if it can be isolated and its result is durable; otherwise use an already-supported Worker strategy that accepts the approved context. No new executor or provider call path without evidence.
- Writer C:\Projects\writer: read-only report/evaluation via versioned CLI; Writer owns findings and source fingerprints.
- Workbench C:\Projects\workbench: candidate review and author decision/apply/undo, using existing interfaces.
- C:\books\harness: read-only during proposal/evaluation. Canonical chapter is never edited by automated execution. Author application is a later Workbench action.

Likely Mission touchpoints to inspect before coding: backend/mission_control/api/harness.py, workflows/service.py, work_observation/envelopes.py, adapters/writer.py, writer/service.py, api/writer.py, api/writer_evaluations.py, api/living_book.py, frontend/src/features/harness/HarnessPage.tsx, frontend/src/pages/LivingBookPage.tsx, frontend/src/pages/WriterPage.tsx. Worker candidates: src/schema/request.ts, src/schema/result.ts, src/server/server.ts, src/core/worker.ts, src/executors/opencode-work.ts, src/models/usage-ledger.ts. Workbench candidates: src/workbench/chapter_improve/, src/workbench/proposals.py, src/workbench/history.py, src/workbench/editorial.py and its author-action API. These are inspection targets, not a pre-authorized file edit list.

## Preflight before any model call

1. Freeze exact chapter/metadata revision and run/read the Writer baseline report. Record its state; do not treat NOT_RUN as zero.
2. Select one actionable finding and bounded passage with the author. Capture source/evidence references and explicit constraints.
3. Confirm Worker health, supported backend, exact effective route/model, route data policy, provider disclosure, fallback behavior, timeout and output limits. Availability is not qualification.
4. Qualify output format/quality on a synthetic, non-book probe. A recent local-model task failed evaluation; do not use Ollama for editorial judgment. Muse Spark contributor is not an editorial default without successful synthetic requalification.
5. Estimate and reserve total investigation cost, including generation and any independent review, under $5.00. Hard block above cap or if no bounded reservation can be made. Reconcile reported usage and clearly label subscription-equivalent estimates versus provider billing.
6. If route, data policy, quality, cost or isolation is unknown, stop without sending passage text.

## Minimum contract and sequence

1. Read-only profile for the book/chapter references owner evidence and freshness; it does not overwrite author metadata.
2. Mission creates an authorized task envelope binding parent objective, chapter hash, finding, allowed passage, evaluation and $5 ceiling.
3. Mission prepares a candidate-only isolated workspace/artifact. Worker can read only the approved context and write only the candidate artifact. Confirm exact sandbox semantics before use; if Worker can escape declared scope, stop.
4. Worker returns candidate text/diff, observed route/usage, request/run IDs and errors. Persist result references in Mission’s existing execution record where possible; avoid copying Worker ledger/evidence.
5. Writer evaluates the candidate at a source revision using its existing report contract. Candidate evaluation requires a supported input path; if Writer cannot evaluate an isolated candidate without mutating registered sources, do not claim independent deterministic validation and return for a revised contract.
6. Independent reviewer assesses frozen baseline/candidate under a predeclared rubric, blind to model where practical; human author decision is distinct.
7. Mission displays source, objective, actors/roles, artifacts, validation, reviewer, resource/cost state and author decision. Workbench owns the actual author apply/undo action.
8. Store a learning note with source/revisions, alternatives, outcome and limitations; no automatic manuscript promotion.

## Minimum data changes

First try existing Mission Work Episode/Objective, Work Envelope, workflow event/artifact references, Worker request/run/acceptance IDs and Workbench proposal/author-action records. Add no database migration unless a concrete field cannot be represented and restart/retrieval tests require it. If needed, add only a versioned task-context manifest and linked project-understanding evidence record; do not duplicate chapter text, Worker's full ledger, Writer's report or author decisions.

## Failure and recovery path

- Preflight unavailable/stale: no dispatch; retain diagnostic.
- Worker timeout/connection loss after dispatch: mark outcome UNKNOWN, keep reservation, query by request ID if available; no duplicate retry until reconciled.
- Candidate violates scope or output contract: reject candidate, preserve raw result and failure evidence; never copy into canonical manuscript.
- Writer report unavailable/stale/partial: show BLOCKED/STALE/PARTIAL, no pass or author apply.
- Evaluator disagreement: preserve both assessments and pause for human decision.
- Author rejects: record decision and rationale; retain baseline; no source mutation.
- Author accepts: Workbench applies the exact reviewed candidate with its existing journal/undo behavior; verify resulting source revision and show it in Mission. Undo stays a Workbench action.

## Test and live qualification plan

Before any service/model operation, use focused deterministic tests for contract validation, scope rejection, stale baseline, duplicate IDs, cost-reservation refusal, redacted project understanding, unknown Worker result, candidate-only path, evaluator non-pass states, and no canonical-source mutation. Use project-recommended focused suites only; defer all long suites unless a release gate requires them. This stage's implementation tests must be reported with wall time and exact filenames.

After deterministic checks, a separately authorized live run may use the qualified Worker route on the selected passage within the $5 cap. Wait for healthy service and configured readiness; do not restart services without operational authorization. Reconcile request IDs, source hashes, Worker-reported model/usage, cost uncertainty, Writer result, independent review, author decision and final file hash.

## Acceptance criteria

- Real source-backed chapter/finding and exact baseline, not a fixture-only workflow.
- At least Mission, Worker, Writer and Workbench fulfill distinct, evidenced roles.
- Authorized context is minimal; canonical book content unchanged until author action.
- Correlation links resolve to the Mission authorization and Worker execution.
- Writer/independent evaluation, author decision and Worker acceptance remain separate.
- Stale, partial, unavailable, unknown-cost and failed states remain explicit.
- Cost reservation never exceeds $5.00; actual reported usage reconciled.
- No unsupported quality or generalized team-learning claim.
- Focused tests pass; live qualification evidence is separate from tests.
- Independent architectural review and owner acceptance are recorded separately.

## Rollback and authority

Candidate artifacts and workflow records are retained with source hashes. Abandoning an attempt deletes or archives only its isolated candidate via the declared cleanup path; no cleanup outside the owned sandbox. Canonical manuscript edit occurs only through Workbench and explicit author action, with its existing undo record. No production service activation, broad schema migration, commit/push or book publication is implied.
