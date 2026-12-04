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
- Latest focused backend rerun: `backend/tests/test_harness_book_purpose.py` 8 passed (1.37s); Python `compileall` succeeds. The test covers the preflight API response and stale/missing/ambiguous source conditions.
- Read-only Mission registry evidence confirms the exact `harness` project and `C:\books\harness` repository root. The source verifier reports exact frozen digest matches for candidates 06, 17 and 27. This verifies candidate freshness; it is not an HTTP exercise of the new route because production Mission was not restarted.
- Integrated REIN-UI-03 and AR-06 as evidence inputs in [34](34-REIN-AR06-ENGINEERING-INPUTS.md). REIN's observation/deep-assessment/current-revision/independent-verification dimensions remain distinct; AR-06's root cause remains unconfirmed.

## Repository baseline

| Repository | Branch / revision | Working tree | Handling |
|---|---|---|---|
| Mission | `main` / `9070595` | 272 dirty entries at latest full-status check | Preserve all; includes Harness, REIN/AR and other concurrent work |
| Writer | `main` / `47f6f647d` | 1 dirty entry | The sole change is the Harness registry entry from HARNESS-02A |
| Worker | `main` / `b588d80` | clean | No changes |
| Workbench | `main` / `9fe6386` | 1 dirty entry (`workbench.cmd`) | Preserve |
| Check | `main` / `306a42b` | clean | CHECK-05 baseline; do not reopen absent new evidence |
| Stephanie | `codex/ar06-loop-live-qualification` / `bf5d2cf2` | 5 dirty entries | Read-only status check; preserve and do not modify |
| Harness book | `main` / `25f0a4e` | 53 untracked entries (`edition-2/` and `edition-2.zip`) | Preserve; outside the registered original corpus and not created here |

At the latest full `git status --short --untracked-files=all` check, Mission showed 272 entries: 45 in this Harness documentation package, 26 under backend, 14 under frontend, 2 under scripts, and 185 under other docs. The earlier 241-entry observation predates this reconciliation. These counts describe observations only and do not assign authorship. The separate Stephanie tree is dirty and was only checked with Git status; no files there were opened or changed during this resumed pass.

Mission `9070595` is the “copy full repair detail and record copy verification” commit and descends from `56a94e6` (“complete Check operational integration”). Check `306a42b` is “bounded config interface and operational integration support.” The book's later commit added chat archives, while the 20 untracked items are a separate `edition-2/` set. The Writer status check confirmed the registered original chapter corpus still matches its baseline.

## R1 authorization boundary

R1 permits deterministic implementation, focused tests and a candidate shortlist. It does not permit model inference, manuscript-passage disclosure to a model, production service restart/deployment, canonical manuscript edits, HARNESS-02B, commit or push. Preserve all unrelated dirty state. The registered original 30-chapter corpus remains the initial target; edition-2 drafts are not selected or promoted.

## Restrictions for the next agent

- R1 and the book purpose are now authorized, so deterministic implementation and focused tests may proceed. Do not use Worker for inference, disclose book passages to a model, restart services, alter canonical book files, or begin HARNESS-02B.
- Do not edit or promote the untracked `edition-2/` content based on the R1 summary.
- Do not change REIN or AR-06 implementation, dispatch pending actions, or touch Workbench's dirty launcher file. Documentation may incorporate accepted evidence under document 34.
- Do not mark the missing review CH02-F01–F08 accepted or resolved; only their IDs are known.
- Keep the $5 investigation cap and Worker-only route rules from [OWNER-DIRECTION.md](OWNER-DIRECTION.md).

## Next actions

1. Continue the typed, source-bound candidate execution and evidence-correlation path without weakening the generic H6 gate.
2. Add fast deterministic integration coverage for envelope registration, mocked Worker request/response, durable candidate ownership, Workbench handoff, evidence correlation, and stale/duplicate/unknown/lost-output failures.
3. Keep Workbench author pairing as an operational blocker; no bypass or service restart is permitted.
4. Preserve document 33's route and cost plan; no inference or passage disclosure until the separate approval boundary is met.
5. Obtain the required independent source review when available. It remains pending; do not claim R1 completion until all implementation/test/review criteria are met.


