# AR-00 Implementation roadmap

Every stage must use short focused tests in touched repositories, an independent review, a recorded source commit and a rollback path. Do not run repository-wide or marked long suites as routine; record intentional skips.

| Stage | Observable outcome / entry | Verification and rollback |
|---|---|---|
| AR-00 | This source-grounded discovery and architecture gate. | Independent acceptance below; no product mutation. |
| AR-01 | MC Review Centre plus the beginnings of an actual read-only Artifact Studio at `/review-studio`, composed from real Writer chapter records and the existing ALIVE reading renderer. Requires source identity/API; no placeholder dashboard counts. | Adapter/API + UI focused tests; disable route/nav/link to roll back. Live demonstration gates operational acceptance. |
| AR-02 | Open one real book/chapter in MC with source hash, owner rendering and exact selection mapping. Requires ALIVE/MC/Workbench read contract and stale behavior. | Source-to-render and selection round-trip tests; keep existing read route, feature flag new entry. |
| AR-03 | Worker-backed alternatives and independent critique shown as bounded drafts with provenance; no canonical write. Requires Worker capability/cost/failure contract. | Scope/preservation/critic isolation tests; disable proposal actions. |
| AR-04 | One approved exact replacement through the single established authority, verified by read-back. Requires named owner/API, idempotency, stale refusal, undo/recovery. | Adversarial apply tests; disable command integration; owner revert for applied test data. |
| AR-05 | Owner state reconciles to MC after event loss/restart; notifications linked to durable truth. Requires ALIVE/ZeroMQ guarantees inventory. | Duplicate/out-of-order/offline recovery tests; polling/read-through fallback. |
| AR-06 | Stephanie opens/resumes and reads the same authoritative review; exact mutations remain explicit. Requires tool identity and shared IDs. | Ambiguous-reference and acknowledgement-vs-approval tests; remove handoff registration. |
| AR-07 | One additional renderer (choose by active work: code diff, research, image/video) selected through artifact adapter. | Untrusted markup/content tests; revert renderer registration. |
| AR-08 | Explainable attention ordering and measured analytics, with owner opt-in for preference evidence. Requires baseline corpus and quality safety. | Reproduce priority reasons and quality holdout; disable ranking. |
| AR-09 | Portfolio adoption/operational qualification, reliability and runbooks. Requires stable prior stages. | Release gate includes recovery, security, cost/quality and rollback; revert deployment/config. |

AR-01 standalone handoff is in `AR-01-HANDOFF.md`. Stage boundaries may be adjusted after missing contract evidence; no infrastructure-only milestone is accepted without visible MC outcome.

## Future capability: historical artifact review

Track a read-only historical review capability after AR-02. It should resolve the source revision tied to a finding, read the exact historical Git blob or immutable artifact, show the current source beside it, and display a diff with the finding evidence and its lifecycle state (outstanding, resolved, superseded or needs reassessment). Reuse Git blob and artifact revision mechanisms already available. Do not expand AR-02's source-selection path or add canonical apply behavior to deliver this roadmap item.

## Runtime compatibility diagnostics backlog (AR-04A-R2)

**Status: deferred; not an AR-04A prerequisite.** Mission Control's application catalogue should eventually report expected versus running implementation identity and capability compatibility. Reuse existing application/runtime registration contracts before adding new fields. Candidate metadata: repository and revision, build identity/dirty state, runtime instance ID, exposed capability IDs and contract versions, expected/observed dependency capabilities, persistence environment/owner, and last successful integration qualification. Detect the case where a listener is healthy but runs an implementation that lacks a required route. Keep this as a small diagnostic capability; do not build a competing deployment manager. Entry should include a bounded contract inventory, tests, and rollback path.

## AR-04A-R3 programme status — 2026-12-02

**AR-04: final safety gate remains open.** The functional pending-proposal workflow is accepted as demonstrated, and R3 closes the stale ALIVE source-digest admission gap and late-critique candidate-binding defect. The final acceptance record is conditional/not accepted for isolated application pending operator authority, exact approval, Writer receipt consumption, remaining reliability/export parser qualification, and independent Worker review. AR-05 through AR-09 remain pending as previously listed. No AR-04B application or AR-04C canonical operation is authorized.

## AR-04-FINAL completion update — 2026-12-02

AR-04-FINAL implemented the missing approval/validation/apply/undo path and durable state readback. Focused Workbench application/admission checks passed 19 tests; focused frontend checks passed 16 tests and the build passed. The Mission backend test runner exited without a report. Live Workbench listeners remain on stale implementations and are not Mission-owned; no live isolated mutation was performed. Canonical and qualification chapter hashes remain unchanged. Independent Worker review status is tracked in `AR-04-FINAL-ACCEPTANCE.md`. AR-05 stays pending until live isolated application evidence is complete.
