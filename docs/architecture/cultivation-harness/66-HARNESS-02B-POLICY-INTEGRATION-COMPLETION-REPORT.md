# HARNESS-02B — Policy integration completion report

**Recorded:** 2026-12-05  
**Authority:** [65 — Policy integration authorization](65-HARNESS-02B-POLICY-INTEGRATION-AUTHORIZATION.md).  
**Disposition:** **Engineering correction qualified; operational experiment stopped at preflight.** No new model dispatch occurred.

## Implementation completed

Mission now validates the recovered DeepSeek result's exact persisted request/execution/reservation identities, response and usage/reconciliation digests, freshness, canonical model ID, observed `deepseek` family and verified family mapping before deriving `metadata.worker_prior`. Luna's passage-free result validator requires the exact canonical GPT-6 Luna identity, verified `gpt` mapping, explicit distinct-family evidence against `deepseek`, reviewer selection evidence, one successful provider attempt, no fallback, exact synthetic output, bounded usage and valid cost evidence.

Mission can now record a typed, append-only pre-provider policy-block event and release the exact claimed allocation only after the correlated Worker evidence passes the block contract. That atomic reconciliation appends one immutable `$0.50` successor reservation, ties it to the blocked execution, enforces the `$3.00` logical allocation and `$5.00` investigation ceiling, and rejects a different second successor. The runtime obtains old results through Mission's authenticated Worker retention getter and validates the exact approved Work Envelope before attempting reconciliation.

The exact owner authorization is preserved in document 65. The Worker evaluator policy was not changed.

## Qualification

- `backend/tests/test_harness_state_aware_probes.py` and `backend/tests/test_harness_worker_results.py`: **17 passed**, 1.26 seconds pytest duration. Synthetic prior-family propagation, response validation, evidence rejection and isolated reservation-block reconciliation passed.
- `backend/tests/test_harness_cross_application_integration.py::test_recovered_synthetic_worker_result_completes_actual_writer_workbench_flow`: **1 passed**, 9.00 seconds. This is the explicitly required long production-boundary fixture; it used synthetic data and no model provider. Other long suites, including the full cultivation lifecycle suite, were deliberately skipped.
- Ruff checks and Python bytecode compilation for changed Mission code passed.
- Pytest emitted two environment warnings: an AnyIO `CallSpec2` deprecation and an unrecognized `timeout` config option; neither affected execution.
- An initial attempt at the cross-application fixture lacked the Writer package paths; rerunning with the registered Writer/Workbench/Worker package paths passed.

## Managed services and preflight evidence

All five core applications were started through `D:\tools\mc.bat`: Worker, Writer, Workbench, Alive and Mission. After deployment, Mission was restarted through the managed lifecycle to load the implementation. At 12:41 UTC all five were healthy and ready; PostgreSQL remained check-only. No optional service was started. No broad process termination occurred.

Live checks confirmed Worker advertises the exact active/private DeepSeek V4.1 Flash and GPT-6 Luna route identities and reports result retention enabled. Writer's live Editing API returned the current, non-stale complete 30-chapter report `edit-20261204T005824203220Z-2fddb251c810`, expected fingerprint, and finding `edfinding:946d2a3c2a26dc70`. Mission status reported the owner approval, active envelope and six-operation plan present; route qualification remains unrecorded and dispatch is disabled.

Two operational prerequisites failed:

1. Workbench `/api/chapter-improve/config` returned `enabled: false` with: `Owner pairing is disabled. Start Workbench with --author-decisions from an interactive terminal.` The managed Workbench process is healthy, but its owner pairing capability is not active. No pairing boundary was bypassed.
2. The historical Luna request `wrq_cc9cc1c1d6d046629a5b2a8549498f4d` returned HTTP 404 from Worker `/v1/work/{request_id}`. Worker result retention intentionally admits only successful `AWAITING_ACCEPTANCE`/`SUCCEEDED` model outputs; the policy-blocked result was not retained there. Document 62 preserves the earlier live observation but not the original digest-bound response artifact now required to reconcile and release the exact claim. The authenticated retention getter was not invoked after the first failed preflight gate.

These failed prerequisites triggered the authorized stop. Mission did not run the route-probe endpoint, create a successor reservation, dispatch a Luna probe, renew editorial reservations, or run the four editorial calls. No Workbench pairing was initiated because its documented mode requires an interactive owner session. No book passage was sent to any model, no canonical source was modified, and no new provider usage or billing was incurred.

## Experiment accounting and retained state

- Historical Worker submissions: **2** (the successful original DeepSeek and the blocked Luna submission).
- Historical provider attempts: **1** (DeepSeek); the Luna block had none. New submissions and provider attempts this turn: **0**.
- The original DeepSeek result and settlement were not redispatched or rewritten. The Luna reservation was not released or replaced because the current authoritative Worker result artifact was unavailable.
- The existing route qualification remains `not_recorded`. No alternatives, Writer validation receipts, candidate-bound Luna assessments, Workbench proposals or cultivation outcome were created.
- Worker usage/billing for any new work: none. Original provider billing remains unknown; allowance-equivalent estimates are not invoices.
- The approved Chapter 17 source binding and canonical manuscript remain unchanged.
- No commit, push, HARNESS-03, extra authorization request or unrelated development occurred.

## Remaining action

Operational completion requires the owner to restore Workbench's normal interactive `--author-decisions` pairing and an authoritative, digest-bound copy of the exact blocked Worker result (or a Worker-supported recovery path for that pre-provider result). The authorization in document 65 remains bounded, but execution must stop until both gates and all remaining freshness checks pass. No approval is requested here for already-authorized operations.


## Read-only evidence recovery follow-up

The authenticated retention getter was subsequently invoked for the exact historical Luna request and returned HTTP 404. The request is also absent from Worker’s current in-memory jobs; the Worker execution ledger has no readable window; no usage record, exact reconciliation setting, matching lifecycle log or located backup artifact supplies the original response digest. Mission still stores the operation as `outcome_unresolved`. The historical result required to release the claim was not recovered, so no release or successor is safe. See [67 — Historical evidence recovery disposition](67-HARNESS-02B-HISTORICAL-EVIDENCE-RECOVERY-DISPOSITION.md). The original DeepSeek response and usage files match Mission’s stored digests and remain inside the 24-hour freshness window, but route qualification remains absent.
