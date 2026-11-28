# CK-03 — Bounded Chapter Editor implementation plan

**Status:** implementation authorized; code and deterministic evidence implemented; operational activation remains pending  
**Gate:** author accepted the CK-02 component matrix with limits documented in `CK-02Q-REVIEW-AND-ACCEPTANCE.md`.  
**Pilot:** frozen Distillation Chapter 03; no manuscript writes, model dispatch, or production FABRIC.

## User experience target

Add a read-only Chapter Editor view to Mission's existing project/book area.
It should select Distillation and Ch03, show the current chapter and metadata
identities, display actual available Writer observations and their freshness,
expose explicit unavailable/unknown states, prepare the two qualified Capsule
prompts, open Stephanie with selected operation context, and link to the
existing Workbench Knowledge graph. This stage does not import responses or
propose/apply a manuscript edit.

## Existing surfaces to extend

| Need | Existing surface |
|---|---|
| Mission book/project navigation | `frontend/src/pages/BooksPage.tsx`, `frontend/src/app/App.tsx` |
| Project book/publishing view | `frontend/src/pages/BookPublishingPage.tsx` at `projects/:projectId/publishing` |
| Existing read/companion experience | `frontend/src/pages/LivingBookPage.tsx` and `/api/living-book` |
| Publication evidence | `backend/mission_control/api/publication.py` and existing publication service/fingerprint modules |
| Stephanie host panel | `frontend/src/features/stephanie/StephaniePanel.tsx`; currently `stephanie.context.v1` accepts repository subject/revision/view and generate-prompt mode |
| Workbench Knowledge graph | `C:\Projects\workbench\src\workbench\knowledge\api.py`: read-only `/api/design/graph` and `/api/design/subgraph`; graph projection is declaration/import based |
| Capsule prompt preparation | Capsule catalog processes `chapter.metadata.generate` and `chapter.research.discover`, composed through existing registered actions and templates |

The first implementation should choose the smallest existing book surface after
confirming its project-to-canonical-book mapping. It must not create a new app,
graph store, prompt compiler, chat panel, or workflow database. The Workbench
repository currently has concurrent untracked work in
`src/workbench/publication_proposals.py` and `tests/test_publication_proposals.py`;
preserve it untouched.

## Proposed read-only projection

Mission should aggregate references and statuses, not calculate quality:

- Canonical book/chapter identity and raw chapter SHA-256.
- Metadata path and raw SHA-256, plus Writer's current validation result.
- Pattern, cruft, and complexity records from Writer, with source revision,
  profile/evaluator identity, findings, and “observation, not defect” labels.
- Capsule package identity/digests and prompt-prepared state; never imply the
  external research or metadata operation ran.
- MRI as `UNKNOWN/BLOCKED` for no-model qualification, with the provenance
  limitation visible.
- Evidence and knowledge-state projections as `NOT_ASSESSED` until Writer
  owner-system records are joined and revision-checked.
- Workbench graph as a link/current declaration graph with partial-join state;
  do not claim a complete intended/observed graph.

Each card keeps capability qualification, input availability, execution,
validation, review, author acceptance, and freshness distinct. No composite
quality score or arbitrary completion percentage.

## Operation resolution and fail-closed boundary

Before any UI action is exposed, record a concrete adapter mapping for each
operation and verify it against the owner registry/API. In particular:

1. Keep Writer metadata validation and Capsule metadata prompt preparation as
   separate operation IDs and result types.
2. Map the deterministic Writer observations to read-only owner APIs/CLI
   facades; do not call shell commands from YAML or the browser.
3. Map the two Capsule process IDs to the existing Capsule host/API boundary;
   reuse Capsule's package builder and process catalog. A Capsule-registered
   process is not yet a Mission-registered action.
4. Keep unresolved operation references disabled. No Hydra target, resolver,
   shell, arbitrary Python, or unregistered action may execute.
5. Keep the source file revision explicitly host-attested unless an upstream
   owner can verify the reference/revision. Independently verify attached
   content against the recorded SHA-256.

The workflow's input prerequisite is the frozen source snapshot. Execution,
validation, independent review, and author acceptance remain typed stage gates;
the missing comprehensive `chapter_integrity` result cannot gate unrelated
qualified read-only operations.

## Stephanie and Workbench handoff

Use the current `useStephaniePanel`/`stephanie.context.v1` mechanism. Its present
schema does not yet carry book/chapter/operation/process/finding fields, so
inspect the Stephanie receiver contract before proposing a backward-compatible
extension. The handoff should include only confirmed, eligible context:
canonical book and chapter, exact source/metadata revisions, selected
operation, relevant finding reference, Capsule process ID, scope, and data
eligibility. Opening Stephanie only attaches context and must not dispatch a
model.

Use Workbench's existing graph URL with project identity and selected chapter
when its API can represent that exact scope. If the current endpoint returns a
book-wide graph or cannot pin Ch03, navigate to the existing Knowledge surface
with an explicit partial/source scope; do not manufacture a chapter-specific
graph in Mission.

## Implementation sequence after the gate

1. Verify Mission project ↔ `C:\books\distillation` mapping and actual source
   identities in a development instance.
2. Implement the read-only backend DTO/projection with per-owner source and
   freshness; unsupported joins stay unknown.
3. Register allowlisted deterministic Writer and Capsule adapters. No inference
   or model dispatch. Prompt preparation remains the Capsule `prepare-prompt`
   boundary.
4. Add a Chapter Editor panel to the selected existing book page; show actual
   source-bound outputs and a specific disabled reason for every unresolved
   action.
5. Extend Stephanie context only if its current receiver cannot express the
   needed fields; retain schema version compatibility and prove no dispatch.
6. Link to Workbench Knowledge and mark the graph partial where joins are absent.
7. Exercise changed-source behavior with a disposable fixture; do not mutate
   Distillation.
8. Run focused Mission backend/frontend and Capsule tests under repository
   policy, report per-test durations, and defer long suites.
9. Obtain independent final implementation review, correct material findings,
   and repeat the review.

## Acceptance evidence

Operational acceptance must use actual Ch03 owner records, not UI fixtures, and
demonstrate: identity, metadata validation, pattern/cruft/complexity outputs,
MRI blocked state, unknown Evidence/knowledge-state joins, both prompt packages,
Stephanie context attachment, Workbench navigation, source-change staleness,
zero model dispatch, and zero manuscript mutation. The Chapter Editor URL is
reported only after it is actually implemented and verified in the controlled
development instance.

## Deferred beyond CK-03

External response import, research verification, joined Evidence/knowledge
state, complete chapter graph, durable/transitive workflow invalidation,
research-aware strengthening, proposal import/apply, semantic-preservation
acceptance, and publication release remain later work.
