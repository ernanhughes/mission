# Applied Harness Engineering — current handoff

**Updated:** 2026-12-04 · **State:** HARNESS-02A-R1 engineering authorized and in progress; operational execution remains gated

## Active work and governing authority

Programme: Applied Harness Engineering. The complete R1 commission and proposed book-purpose contract were recovered and verified against `SHA256SUMS.txt` on 2026-12-04. The programme owner approved the R1 implementation commission and confirmed the book-purpose contract in the current conversation on 2026-12-04. See recovery event [31](31-HARNESS-02A-R1-SOURCE-RECOVERY.md), [26](26-HARNESS-02A-R1-COMMISSION.md) and [27](27-HARNESS-BOOK-PURPOSE.md). R1 engineering may proceed within the commission. HARNESS-02B is not authorized; see [28](28-HARNESS-02B-APPROVAL.md).

## Completed evidence

- HARNESS-00/01 planning package exists through document 24.
- HARNESS-02A source work from the previous authorized stage exists in Mission: read-only three-project profile endpoint; candidate-only gate for the Harness book; Mission Harness UI; focused tests.
- Writer's `harness` project entry is present in `C:\Projects\writer\config\web\projects.yaml`, training disabled. The exact diff is attributable to HARNESS-02A and was verified against the file.
- Writer report `edit-20261204T005824203220Z-2fddb251c810` covers the registered original 30-chapter corpus, source revision `b27b6a5`, fingerprint `2fddb251c810768e32830a9bdd98bae0ee80c8e34f8545b0f761ca76753b0138`. A read-only Writer status check returned `NEEDS_REVIEW`, `stale: false`. It does not cover unregistered `edition-2/` drafts.
- Mission H6 remains unsuitable for chapter work: free/local-only route restriction, no bounded chapter context, no isolated candidate workspace. Workbench Chapter Improve reports disabled because author pairing is disabled.
- Production Mission on port 8790 and the core services were healthy in `mc status`. Port 8791 had no listening socket; its expected shutdown was not changed.
- No inference, book passage disclosure, canonical manuscript edit, service restart, commit or push occurred in this context-reconciliation stage.

## R1 work completed in the current engineering pass

- Recorded the owner-confirmed book purpose as a versioned runtime projection with provenance and objective alignment; added candidate-specific deterministic bindings to the frozen Writer report, exact finding, source digest and approved objective.
- Updated Mission's project-understanding response to expose confirmed Harness book purpose. Project authorization resolves exact registered IDs and rejects ambiguous basename identity.
- Added structured fail-closed handling for known pre-dispatch H6 gate/envelope/Worker preflight failures. The generic `/api/harness/executions` authorization was not relaxed.
- Corrected Harness UI outcome classification for known pre-dispatch rejection, duplicate submission requiring inspection, and genuinely uncertain post-dispatch state.
- Prepared a three-candidate shortlist and a Worker/Workbench preflight. Workbench author pairing is disabled; it remains a blocker and was not enabled or bypassed.
- Added deterministic R1 tests and a long-test annotation for the browser-driven Harness UI test. The isolated frontend submission-outcome suite passes 2/2 (0.78s); Python `compileall` succeeds. `git diff --check` reports only Git's existing LF-to-CRLF working-tree warnings.
- Added `POST /api/harness/cultivation/preflight`, a read-only source binding check over fixed candidate IDs and exact Mission-registered Harness roots. It rejects stale/ambiguous sources, returns no passage text, and cannot dispatch. Details are in [35](35-HARNESS-02A-R1-SOURCE-PREFLIGHT.md).
- Added `backend/mission_control/harness_cultivation.py`, a typed private Worker payload builder and structured-response validator. It binds exact verified source bytes and the candidate's fixed line range to purpose, finding/report identities, objective/rubric and opaque correlation references. It does not dispatch; its authorization reference is syntactically checked but not Work Envelope-verified.
- Added a deterministic adapter from one validated alternative to Writer's existing `writer.editorial-candidate-request/1` request. It uses Writer's registered content-relative chapter path and binds the exact normalized source span, Writer finding/report, Worker request and alternative identity. It makes no HTTP call. Writer's existing immutable receipt API/store is the correct durable owner; see [36](36-HARNESS-02A-R1-WRITER-HANDOFF.md).
- Added `resolve_active_cultivation_envelope`, which queries Mission's server-owned EnvelopeService and verifies active state, programme/stage, objective, finding, policy and the exact fixed-scope commission digest. It does not authorize dispatch and is not yet wired to an HTTP orchestration route.
- Read-only source review found Writer already exposes POST/GET editorial-candidate validation endpoints backed by its immutable receipt store. Workbench's Chapter Improve interface is separate and requires both paired author authority and PostgreSQL; its current config reports owner pairing disabled. No Writer or Workbench files or runtime settings were changed.
- Latest focused backend rerun: `backend/tests/test_harness_book_purpose.py` 12 passed (0.23s); Python `compileall` succeeds. Tests cover preflight, stale/missing/ambiguous sources, exact Worker/Writer request-span bindings, active Work Envelope scope/digest validation, private/resource limits and rejection of altered protected content.
- Read-only Mission registry evidence confirms the exact `harness` project and `C:\books\harness` repository root. The source verifier reports exact frozen digest matches for candidates 06, 17 and 27. This verifies candidate freshness; it is not an HTTP exercise of the new route because production Mission was not restarted.
- Read-only Worker catalogue/preflight recheck confirms the configured private DeepSeek/Luna routes and `attempts_per_route: 1`, but both current preflights say `PROCEED_WITH_UNKNOWN_STATE` with quota unobserved. No discovery or inference was run; account admissibility remains unknown. The generation output allowance was revised to 1,200 tokens for three alternatives; updated estimate remains far below the $5 cap in document 33.
- Integrated REIN-UI-03 and AR-06 as evidence inputs in [34](34-REIN-AR06-ENGINEERING-INPUTS.md). REIN's observation/deep-assessment/current-revision/independent-verification dimensions remain distinct; AR-06's root cause remains unconfirmed.

## Repository baseline

| Repository | Branch / revision | Working tree | Handling |
|---|---|---|---|
| Mission | `main` / `9c06a62` | 14 dirty entries at latest check (13 modified, 1 new R1 document) | Preserve; includes this R1 work and any concurrent work |
| Writer | `main` / `4347ff10c` | clean | Read-only source review; no files changed |
| Workbench | `main` / `d56221b` | clean | Read-only source review; pairing remains disabled in runtime |
| Worker | `main` / `b588d80` | clean | No changes |
| Harness book | `main` / `25f0a4e` | 53 untracked entries | Preserve; outside the registered original corpus and not created here |

The current Mission count includes the pre-existing R1 changes and documents updated in this resumed pass; it is an observation, not an authorship assignment. The Workbench and Writer branches advanced since the prior handoff, and their current working trees are clean. The book's untracked corpus remains outside the registered original 30-chapter baseline. Earlier repository observations are retained in `SOURCE-REGISTRY.md` as historical snapshots.

## R1 authorization boundary

R1 permits deterministic implementation, focused tests and a candidate shortlist. It does not permit model inference, manuscript-passage disclosure to a model, production service restart/deployment, canonical manuscript edits, HARNESS-02B, commit or push. Preserve all unrelated dirty state. The registered original 30-chapter corpus remains the initial target; edition-2 drafts are not selected or promoted.

## Restrictions for the next agent

- R1 and the book purpose are now authorized, so deterministic implementation and focused tests may proceed. Do not use Worker for inference, disclose book passages to a model, restart services, alter canonical book files, or begin HARNESS-02B.
- Do not edit or promote the untracked `edition-2/` content based on the R1 summary.
- Do not change REIN or AR-06 implementation, dispatch pending actions, or touch Workbench's dirty launcher file. Documentation may incorporate accepted evidence under document 34.
- Do not mark the missing review CH02-F01–F08 accepted or resolved; only their IDs are known.
- Keep the $5 investigation cap and Worker-only route rules from [OWNER-DIRECTION.md](OWNER-DIRECTION.md).

## Next actions

1. Add the R1 deterministic orchestration contract and mocked lifecycle tests for verified envelope identity, Worker request/response, Writer receipt creation/retrieval, Workbench handoff, evidence correlation and stale/duplicate/unknown/lost-output failures. Keep all external execution behind existing authorization gates.
2. Connect live Worker dispatch only after the separate HARNESS-02B approval boundary is satisfied; keep the generic H6 gate unchanged.
3. Keep Workbench author pairing as an operational blocker; no bypass or service restart is permitted.
4. Preserve document 33's route and cost plan; no inference or passage disclosure until the separate approval boundary is met.
5. Obtain the required independent source review when available. It remains pending; do not claim R1 completion until all implementation/test/review criteria are met.

## HARNESS-02A-R1 lifecycle progress — 2026-12-04

- The deterministic coordinator is now implemented in `backend/mission_control/harness_cultivation.py`. It verifies current source and the authoritative active envelope, then requires a separate HARNESS-02B authorization port before making a single Worker dispatch.
- After dispatch, it validates the structured three-candidate result, requires Writer's durable exact-source receipt for each candidate, retrieves the receipt and verifies current-source freshness plus deterministic PASS gates, then calls the Workbench service-candidate admission boundary. Success means pending proposals exist; it does not mean semantic quality was independently established, author approval was given, or the manuscript was changed.
- Workbench's existing service-candidates route now accepts an additive `mission_cultivation` provenance shape. It keeps the legacy ALIVE mode, records Mission's source/envelope/finding and Writer receipt references, and does not invent a critique record. Workbench still owns exact current paragraph binding and human approval/application controls.
- Tests use synthetic source bytes and injected service substitutes. Mission lifecycle and book-purpose tests pass 19/19 in 0.27s; the focused Workbench mission-provenance service-admission case passes in 0.16s (1.69s process time, including setup). These never dispatch a real Worker request or call production Writer/Workbench. The Workbench case is selected from a `long`-marked test module because it directly exercises the changed boundary.
- The domain coordinator remains an injected service, not an exposed Mission UI/API action. No production HARNESS-02B authorization/reservation provider is present. The injected authorization verifier must confirm separate approval and a persisted reservation/estimate within the $5 investigation ceiling; until those exist, there is no production dispatch path.
- Writer's exact-candidate-validation test has been verified at 5 passed in 1.41s. Its no-install PowerShell invocation is documented in Writer's `docs/development/testing.md`.
- No production restart, model call, passage disclosure, manuscript modification, commit or push occurred. Independent review remains outstanding, so R1 stays in progress.


