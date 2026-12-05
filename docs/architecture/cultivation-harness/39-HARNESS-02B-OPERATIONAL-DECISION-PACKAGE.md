# HARNESS-02B — Operational decision package

**State:** Owner decisions D1–D7 received (document 49); operational preflight remains in progress and live execution is gated by the conditions below.
**Updated:** 2026-12-04.  
**Authority:** Owner authorization [49](49-HARNESS-02B-OWNER-AUTHORIZATION.md), recorded in [28](28-HARNESS-02B-APPROVAL.md). Probes are approved only after operational prerequisites; passage disclosure and editorial calls are conditional on successful probes and operational preflight. Deployment, restarts and canonical edits remain separately gated.

**Planning update:** Document [47](47-HARNESS-02A-R1-FINAL-ENGINEERING-CLOSURE-REPORT.md) closes R1. The owner has authorized two passage-free probes and a four-call editorial workflow within a six-call maximum and approved a `$3.00` application reservation plan under the `$5.00` ceiling. The probes await operational preflight; manuscript disclosure and editorial calls remain conditional. No reservation has yet been provisioned and no call has been run under this authorization.

## Read-only revalidation — 2026-12-04

This snapshot follows the owner's acceptance of synthetic R1 closure and explicit D1–D7 authorization. It records source/runtime observations and does not waive operational prerequisites or separately gated deployment/restarts.

| Check | Current observation | Limit |
|---|---|---|
| Registered project | Writer configuration maps `harness` to `C:\books\harness`, uses `content\books\harness`, and has training disabled. | The original registered 30-chapter corpus remains the target; unregistered `edition-2/` materials are excluded. |
| Candidate source | `C:\books\harness` HEAD is `25f0a4ed4c34c7d955c0666a9e36cc95347b4e86`. `content/books/harness/17-chapter.md` SHA-256 is `ca7fcd29f162acb7761aca8a54fe255f5b816b036d15e3d1fd99b5a2af8b591e`, matching document 32. The file is byte-identical to the Writer baseline revision `b27b6a59ea1d69f676c2a54a5ec69a6f93a50ebd`; only unregistered `edition-2/` work is dirty. | Source identity is revalidated; Candidate 2 is still only proposed. |
| Writer finding | Report `edit-20261204T005824203220Z-2fddb251c810`, report SHA-256 `c496af870711f8f6bb1b3dd33ddabc478ac21707a978f84b60700cac717257c7`, project fingerprint `2fddb251c810768e32830a9bdd98bae0ee80c8e34f8545b0f761ca76753b0138`. Finding `edfinding:946d2a3c2a26dc70` remains a `READABILITY.LONG_SENTENCE` human-review signal, not a confirmed defect. | It does not establish editorial quality or owner selection. |
| Worker service | Readiness is healthy at `127.0.0.1:7317`. The live catalogue has the intended exact routes and dedicated `harness.cultivation.generator` / `.evaluator` policies: DeepSeek V4.1 Flash and GPT-6 Luna, `private`, one attempt, no fallback route. | Catalogue pricing is still dated 2026-11-08. Route verification is `unverified`; live account, quota and billing are unknown. |
| Worker route state | Read-only GET preflight for both route IDs returned `PROCEED_WITH_UNKNOWN_STATE`; authentication, model availability, request admissibility and quota are `UNKNOWN`. Availability cache is empty (`discovered_at: null`, `models: []`). | This is not a successful route qualification. No POST probe or inference was made. |
| Application readiness | `mc status` reported Worker, Writer (`8010`), Workbench (`7420`) ready; `mc status mission` reported Mission (`8790`) ready. PostgreSQL was listening. | Readiness does not prove which dirty R1 source revision is loaded by the current Mission process. No DB write, deployment, restart or pairing change occurred. |
| Workbench author path | Read-only `GET /api/chapter-improve/config` reports `enabled: false`; owner pairing is disabled and requires the documented interactive author-decisions path. | This remains an operational blocker. No bypass or restart was attempted. |

Mission's read-only project profile confirms project `harness`, kind `book`, active, with confirmed purpose revision `1.0.0`; its allowed effect is `candidate_artifact` and execution remains blocked pending HARNESS-02B. The read-only candidate preflight for `candidate-17-durable-journal` returned the matching chapter, finding, Writer report fingerprint and source SHA, with `dispatch_authorized: false`, `dispatch_started: false`, and blocker `HARNESS_02B_REQUIRED`.

**Objective-binding discrepancy to resolve before approval:** the Mission candidate preflight's fixed objective is “How to recover from failures.” The proposed operational framing below—durable spend decisions, replay, idempotency, corruption and terminal-state recovery—must remain a bounded elaboration of that governing objective. Confirm that relationship in the owner decision; do not silently substitute the proposed wording for the Mission gate.

The exact owner-approved passage, bounded objective and Writer reference are in [document 32](32-HARNESS-02A-R1-CANDIDATES.md) and authorization [49](49-HARNESS-02B-OWNER-AUTHORIZATION.md); its source fingerprint has just been rechecked. It remains undisclosed to Worker pending successful probes and operational preflight.

## Proposed first investigation

**Owner-selected target:** Candidate 2, Chapter 17, “A ledger refusing the fifth request,” approved by decision D1. The objective remains Mission's fixed “How to recover from failures,” with the approved bounded sub-objective in document 49.

| Binding | Proposed value |
|---|---|
| Project / purpose | Harness Engineering From First Principles / confirmed purpose revision `1.0.0` |
| Writer report | `edit-20261204T005824203220Z-2fddb251c810` |
| Writer report fingerprint | `2fddb251c810768e32830a9bdd98bae0ee80c8e34f8545b0f761ca76753b0138` |
| Finding | `edfinding:946d2a3c2a26dc70` (`READABILITY.LONG_SENTENCE`, a human review signal, not a proven defect) |
| Chapter / source | `chapter:harness:17-chapter`, `content/books/harness/17-chapter.md`, frozen source SHA-256 `ca7fcd29f162acb7761aca8a54fe255f5b816b036d15e3d1fd99b5a2af8b591e`, lines 387–400 |
| Proposed task framing under Mission's fixed objective | Explain durable spend decisions versus event history, replay, idempotency, corruption and terminal-state recovery |
| Proposed effect | Three isolated pending candidate artifacts; no canonical manuscript write |

The exact owner-visible passage is retained in document 32. No passage was sent to a model. The owner selected Candidate 2 and approved disclosure of only the exact lines 387–400, subject to successful probes and operational preflight; see document 49. Source/report identity must still pass the current preflight before disclosure.

## Independent evaluation rubric proposed for this experiment

Apply each criterion to each of the three alternatives. The evaluation is about educational improvement; the `READABILITY.LONG_SENTENCE` finding is only the reason this passage received human attention.

| Criterion | Evaluation question |
|---|---|
| Technical accuracy | Are all source-supported technical claims preserved and correct? |
| Conceptual clarity | Can a reader distinguish expenditure authorization from event history and reconstructed state? |
| Educational progression | Are the concepts introduced in a useful sequence? |
| Recovery explanation | Does the passage explain how replay supports recovery, and where idempotency and terminal-state enforcement fit? |
| Precision | Does it avoid guarantees not demonstrated by the cited example? |
| Readability | Does it reduce cognitive load without removing necessary substance? |
| Integration | Does it preserve a useful connection to Chapter 4's record-versus-projection distinction? |

The evaluator should compare each alternative against the original passage and state evidence and trade-offs. Do not optimize for sentence length or treat an evaluator score as author approval.

## Proposed Worker routes and disclosure

- **Generation:** Worker policy `harness.cultivation.generator`, exact route `default_deepseek_go` → `opencode-go/deepseek-v4.1-flash`, private data policy, one invocation, no fallback, bounded text-in/structured-candidate-out request.
- **Independent evaluation:** proposed Worker policy `harness.cultivation.evaluator`, exact route `default_luna_go` → `opencode-go/gpt-6-luna`, private data policy, one invocation per candidate, reviewer role and distinct-family requirement. The coordinator, result recovery, separate reservation claims, digest-bound assessments and Workbench provenance are qualified only with synthetic Worker results. No live model result exists.
- Both policy definitions parse locally. Current account credentials, quota, and request admissibility remain unknown; no live probe or inference was performed. Subscription rates are allowance-equivalent estimates, not an invoice or provider-enforced cap.
- The Worker path has no filesystem or external tool executor. The 1,200-token input limit is currently an estimate, not a hard tokenizer-enforced cap.

## Resource plan

The operational proposal separates qualification, editorial calls and any correction:

| Purpose | Proposed calls | Route | Dated allowance-equivalent estimate |
|---|---:|---|---:|
| Live Worker route-admission probe, synthetic passage-free input | 1 | DeepSeek V4.1 Flash | $0.0001536 (doc 33 bound) |
| Live Worker route-admission probe, synthetic passage-free input | 1 | GPT-6 Luna | $0.0007200 (conservative per-evaluation estimate) |
| Generate three alternatives | 1 | DeepSeek V4.1 Flash | $0.0009000 |
| Evaluate each alternative | 3 | GPT-6 Luna | $0.0021600 |
| **Total before any correction** | **6** |  | **$0.0039336** |

The two route-admission probes are live Worker/provider calls with synthetic, passage-free input. They are authorized within D4 but not yet run; each still requires all operational prerequisites. They are distinct from the four editorial calls and are not “synthetic model execution.” Current route availability and catalogue pricing remain unknown; refresh both Worker preflights and estimates before any operational request. The Luna probe estimate deliberately uses the full dated per-evaluation estimate as a conservative cap, not a recalculation from current pricing. Estimates come from the recorded 2026-11-08 catalogue schedule and are allowance-equivalent, not provider invoices or an enforced billing cap.

The approved **$2.00** application-side reservation covers the four editorial calls (`$0.50` per call). The two separate route probes have a combined dated estimate of **`$0.0008736`** and a `$0.50` application reservation each. Together the approved six-call application-side reservation is **$3.00**, leaving `$2.00` unreserved under the **$5.00** investigation ceiling. The approved plan authorizes no correction, retry, fallback or ordinary-workflow comparison call. No reservation is currently provisioned.

This is an approved application reservation plan, not expected provider billing. The underlying per-token estimates remain historical and must be refreshed from a dated catalogue during operational preflight; current route admissibility and quota cannot be inferred from the read-only preflight.

Track these separately after any separately authorized operation:

- Estimated allowance-equivalent cost and range basis.
- Reserved application amount and cumulative investigation commitment.
- Worker observed usage and its evidence digest.
- Provider billed amount only when Worker supplies evidence explicitly marked billed; otherwise leave it unknown.

## Isolation, application path and recovery

- **Qualification fixture:** synthetic-only. Document 47 records the actual Worker HTTP server, Mission SQLite persistence, Writer API/receipt store and Workbench API/proposal store in one isolated fixture. The Worker model provider and Writer's deterministic validation engine are substituted; no real model or manuscript text was used.
- **Writer:** would validate the exact span and persist an immutable receipt. No Writer call has been made by this work.
- **Workbench:** would admit only pending proposals with `independent_evaluation: not_run` until a bound assessment exists. Current pairing/Chapter Improve remains disabled; no bypass is permitted. A normal owner-approved pairing process is a separate operational blocker and no service restart is requested here.
- **Author decision:** remains explicit in Workbench. Neither generated nor evaluated proposals may apply to canonical manuscript without the existing author acceptance transaction.
- **Recovery:** the isolated fixture demonstrates Worker-owned bounded retention and retrieval after Worker process loss for generation and evaluator results. Production retrieval remains dependent on local Worker configuration and the separately authorized operational path. An unresolved or unavailable result remains fail-closed; no inference retry is authorized.

## Practical value measurements

Capture elapsed time from authorization to pending Workbench handoff, number and duration of human interventions, estimated/reserved/Worker-reported usage (keep provider-billed cost unknown unless observed), candidate quality against the rubric, usefulness of the independent assessments, recovery behavior, and whether the synthetic outcome record can be retrieved by the next matching task. The owner should judge candidates against the unchanged source; no canonical edit is part of this experiment.

The requested ordinary AI-assisted editorial comparison is not yet operationally defined. The unchanged passage is a source baseline, not a fair ordinary-workflow treatment. A separate control workflow may consume another model call and disclose the same passage; do not add it to the six-call plan without a separately bounded decision. Record this limitation rather than claiming that a successful API sequence proves practical value.

## Activation and rollback plan — not authorized

1. D4 authorizes the two passage-free probes once every operational prerequisite is verified. Provision one exact-scope `$0.50` reservation per route through Mission's existing approved-proposal/Work-Envelope path before dispatch. Use the exact synthetic prompt and one-attempt bounds in document 33; stop on unknown/blocked outcomes and do not retry. Once eligible, Mission's harness coordinator must own execution; do not manually call each application and assemble a simulated success.
2. D1–D3 select Candidate 2 and conditionally approve disclosure of only the exact lines 387–400 passage. After both probes pass and operational preflight is satisfied, provision the four-operation `$2.00` editorial reservation through Mission's existing approved-proposal/Work-Envelope path. The endpoint only provisions from an already recorded human approval and cannot create approval or dispatch work.
3. Before any service change, verify the live Mission runtime contains the accepted R1 source. The current health check does not establish this because R1 worktrees remain dirty. If deployment is needed, prepare a source/revision-specific deployment and rollback plan and obtain separate owner authorization; no commit, push or restart is authorized here.
4. Worker recovery is opt-in. The Worker service requires `WORKER_HARNESS_RESULT_RETENTION_DIR` and `WORKER_HARNESS_RESULT_RETENTION_KEY` (key length at least 32 characters). Configure them only in the protected service environment, never in the approval package or logs. Verify retention readiness without exposing the key. Its production enabled state is currently unknown.
5. D7 approves normal interactive Workbench author pairing in principle. Chapter Improve is currently disabled. Use only the normal owner-controlled interactive `--author-decisions` path. Any required configuration or restart remains separately gated and needs an exact activation/rollback plan plus explicit authorization; do not bypass pairing.
6. Writer is healthy and the registered Harness project remains training-disabled. No Writer restart is identified by current evidence. Preserve the existing Work Outcome database and verify the live Mission schema before execution; R1 qualification used temporary stores and did not modify production data.
7. On transient response loss, recover the exact retained result by request/operation/authorization/reservation identity. If recovery is unavailable or ambiguous, stop and preserve the claim; never issue a replacement call automatically. Keep proposals pending and the canonical manuscript unchanged. Roll back only approved service/configuration changes, and remove temporary retention data under its configured expiry/cleanup policy.

## Owner decisions received and remaining gates

Owner decisions D1–D7 are recorded as approved in [document 49](49-HARNESS-02B-OWNER-AUTHORIZATION.md). D3 disclosure and D6 editorial execution are conditional on both route probes succeeding and the operational preflight clearing. D5 approves the `$3.00` reservation plan but funds remain unreserved until valid Mission approval/envelope records exist. D7 approves interactive pairing in principle but authorizes no restart.

No live execution is eligible until all operational preflight checks pass. If any configuration, deployment or restart is required, stop and present the exact activation/rollback plan for separate authorization.

This document records the approved conditional plan and outstanding gates. It does not itself create an authorization event, proposal or reservation, dispatch Worker, disclose a passage, write to Writer/Workbench, restart a service or authorize canonical manuscript changes.

## Live operational preflight — 2026-12-04

**Decision: STOP before route probes or editorial execution.** Owner decisions D1–D7 are recorded, but multiple explicit preconditions fail or remain unverified. No model call, reservation, manuscript disclosure, application write or service operation was performed.

Verified read-only evidence:

- Mission, Worker, Writer and Workbench report healthy. Mission's manual process PID 12780 started at 22:04:41 UTC with `python -m mission_control --host 127.0.0.1 --port 8790`; OpenAPI exposes the reservation route. Its focused source files were last modified before startup and are clean in the working tree. This establishes the current Mission source launch, but not a future modified request builder.
- Mission's candidate preflight returned `dispatch_started: false`, `dispatch_authorized: false`, the approved finding/report identifiers and the expected Chapter 17 SHA-256 `ca7fcd29f162acb7761aca8a54fe255f5b816b036d15e3d1fd99b5a2af8b591e`. The registered book file independently hashes to that same value.
- Mission's live OpenAPI exposes the read-only cultivation preflight and reservation provisioning routes, but no 02B cultivation dispatch route. The `run_cultivation_lifecycle` coordinator is present in source but has no live API/UI caller; `retained_result_getter` is likewise only used by tests and is not wired into the production coordinator. The generic `/api/harness/executions` route does not establish that the authorized cultivation sequence is connected. Therefore the required actual coordinator workflow cannot currently be invoked through Mission.
- **D2 does not bind to execution.** Mission returns only the fixed objective “How to recover from failures” and six generic rubric entries. The approved bounded sub-objective and seven criteria in this document are absent from candidate preflight and the current request-builder implementation. The generator and evaluator requests therefore do not yet bind the owner's approved D2 scope.
- A read-only database transaction confirmed database `mc`, `transaction_read_only=on`, tables `settings`, `wo_execution_links`, `wo_work_envelopes`, `wo_proposals`, and schema migration 55 (`055_rein_actions.pg.sql`). No database write or reservation provisioning occurred.
- Worker PID 27596 started at 19:06:10 UTC. The current Worker HEAD `e1f5e54` adds result retention, including `src/factory.ts` modified at 19:07:35 UTC; therefore this process predates and cannot have loaded that implementation. The current `/health` catalogue shows both target routes and private policy labels but reports authentication, model availability, request admissibility and quota as `UNKNOWN`. Published estimates still use the 2026-11-08 schedule and are allowance-equivalent, not invoices.
- Writer PID 42060 is healthy. A live GET for report `edit-20261204T005824203220Z-2fddb251c810` with project `harness` returned `CI_NOT_FOUND`; the report's currentness could not be established through Writer. The chapter digest remains correct, but the report/finding source must be restored or independently revalidated before disclosure.
- Workbench PID 21212 started at 19:06:36 UTC, before current HEAD `1ced927` (21:31 UTC), whose changes include candidate-admission code. `GET /api/chapter-improve/config` returns `enabled: false` because owner pairing is disabled. `--author-decisions` requires an interactive TTY; the current hidden managed launch does not supply one.

### Exact activation and rollback decision required

The following activation items remain before any call. The owner-approved D2 values have now been bound in the Mission source, but that correction is uncommitted and not loaded by the current Mission process. No service/configuration change, reservation or inference was performed.

1. **Mission D2 binding and coordinator path:** the narrow source correction is prepared in `harness_book_purpose.py` and `harness_cultivation.py`. It binds the approved sub-objective and seven criteria to candidate preflight, the Work Envelope digest, generator prompt/metadata, evaluator prompt/metadata and assessment validation. Focused checks passed: `test_harness_book_purpose.py` 12/12 and `test_independent_evaluator_contract_binds_synthetic_assessment_to_candidate` 1/1; both are synthetic and dispatch-free. The live Mission process predates this edit. In addition, no production API/UI route invokes `run_cultivation_lifecycle`, and Worker result recovery is not wired into that coordinator. Implement and qualify the narrowly scoped 02B operator/coordinator path for the two passage-free probes and the four-call lifecycle, with existing Mission approval/reservation/claim/settlement gates and exact recovery identity. Then, only after separate restart approval, run `D:\tools\mc.bat restart mission`; verify health, exact source hashes, live seven-item preflight, coordinator's fail-closed authorization, and that no dispatch begins before formal authorization/reservation. Roll back only this D2/coordinator patch after verifying the exact touched-file diff, then run `D:\tools\mc.bat restart mission`; preserve unrelated dirty/untracked files.
2. **Worker/Mission retention:** provision a dedicated 24-hour Worker result directory under the current user's local application-data area with ACL limited to that user and SYSTEM. The key must be at least 32 characters and must not be stored in a command line, repository, report or logs. No protected secret-injection or Mission recovery-key mechanism is currently attested. Before execution, implement and qualify a user-bound DPAPI-encrypted key file with hidden injection into both Worker and Mission process environments, expose only a non-secret Worker retention-ready boolean, and wire Mission's existing `retained_result_getter` into the actual coordinator. Test that the key is never logged and that matching results recover without redispatch. Then use `D:\tools\mc.bat restart worker` and the approved Mission restart; verify updated startup times, target route/policy, retention-ready state, loopback listener and synthetic retrieval behavior. Roll back by stopping affected services, removing only the protected key/config and empty retention directory, then starting Worker with retention disabled; do not delete any nonempty result artifact without owner direction.
3. **Workbench pairing and loaded candidate path:** after separately approved restart, stop the managed instance with `D:\tools\mc.bat stop workbench`. Start the normal interactive path in an already-open PowerShell terminal (no new console): from `C:\Projects\workbench`, run `.\workbench.cmd --author-decisions`; complete the normal owner pairing in the browser and keep that process alive for the review. Verify `/api/chapter-improve/config` is enabled and proposals remain pending. Roll back by Ctrl+C in that same terminal, verify port 7420 is released, then run `D:\tools\mc.bat start workbench` and verify healthy status. Do not pass `--author-decisions` through the hidden launcher or bypass the TTY requirement.
4. **Writer report and approvals:** re-establish report/finding currentness through Writer's supported read-only report path; the current API lookup returns `CI_NOT_FOUND`. Before creating reservations, use Mission's existing human-approved proposal and active Work Envelope path. The chat authorization is not itself a persisted reservation, and no active approved envelope/reservation was created or inferred during this check.
5. After the above changes are separately authorized and verified, refresh the exact route estimates and application reservation plan. Then—and only then—run the two approved passage-free Worker probes through Mission's coordinator. Continue to the four editorial calls only if both probes pass and the remaining conditions still hold. Keep the six-call cap, `$3` reservation, `$5` ceiling, no retry/fallback/correction/comparison, no pairing bypass and no canonical edit.

No activation command was issued. Separate owner approval is required for the service restarts and remaining Worker/Workbench configuration work. The D2 source correction remains uncommitted and reviewable in the working tree. Rollback must preserve all existing concurrent repository state and must not reset or clean any repository.

### Mission D2 source correction — prepared, not deployed

The approved sub-objective and seven criteria are now bound in the current Mission working tree: candidate preflight returns them; the canonical Work Envelope scope digest includes them; generator and evaluator prompts and metadata carry them; and evaluator validation uses the same fixed rubric. Mission HEAD remains `0603f34`; the two changed source-file SHA-256 values are `EFB516C38BF3DF9F57B140F171E3B6ADBD1D220533442120C072CC139A387A59` (`harness_book_purpose.py`) and `2C6E5AEA4474E64080590320424CE756951A8C0197E5F3EC97B5272EC826FAFE` (`harness_cultivation.py`).

Focused verification passed: `backend/tests/test_harness_book_purpose.py` 12/12 in 0.35s; the one directly targeted test `test_independent_evaluator_contract_binds_synthetic_assessment_to_candidate` in the long-marked lifecycle module passed 1/1 in 0.31s (21 tests deselected; full long module not run). The lifecycle test runner printed “Background verification queued”; no corresponding pytest/test process remained running when checked. A Starlette TestClient deprecation warning remains. No Worker or model requests were made by the tests.

The production Mission process still predates this source edit; live preflight therefore continues to show the old generic rubric until a separately approved restart.

## HARNESS-02B activation work — authorization supersedes prior gate

The programme owner supplied document [50](50-HARNESS-02B-ACTIVATION-AUTHORIZATION.md), which supersedes the earlier requirement for separate authorization of the listed implementation, Worker/Mission restarts, normal interactive Workbench pairing, and Writer report revalidation. Those actions are now authorized under the exact six-call, `$3` reservation, `$5` ceiling, no retry/fallback, no canonical edit, and no commit/push limits in document 50.

Completed in the current working tree, not yet deployed:

- **ACT-01:** confirmed the duplicate evaluator-scope validator definitions were identical and removed the duplicate.
- **ACT-02:** outcome classification now derives from Worker execution provenance; missing provenance is unresolved and incomplete provenance is synthetic/unverified. No caller-supplied classification is accepted.
- **ACT-03:** outcome persistence failure now returns `partial_outcome_persistence_failed` and preserves already admitted pending proposals and evidence.
- **ACT-04:** the Workbench instruction digest now binds the full approved educational objective, sub-objective, and seven-item rubric; the production handoff verifies those values against the Worker request metadata.
- **ACT-05:** learning remains locally retrievable and is retained by reference/digest, but its text is no longer included in external generation prompts.
- Worker health now exposes only `harness_result_retention_enabled`; focused Worker tests and type checking pass.
- The shared lifecycle launcher now has user-bound DPAPI key provisioning and per-process environment-block injection for Worker and Mission. It parses, but the service activation/runtime injection has not yet been verified.

Focused verification: Mission purpose, lifecycle, Worker-result recovery and Harness API files passed **55/55** tests (0.69s test time; the project plugin was disabled because it aborted before collecting these focused tests). Ruff passed for all touched Mission files. Worker server and bounded-retention files passed **22/22** tests, `bun run typecheck:worker` passed, and the lifecycle script parsed successfully. A Starlette deprecation warning and three unused AITest pytest config warnings remain.

**Remaining blockers before any route probe:** Mission's production coordinator/action is still not wired to invoke the lifecycle and recovery getter; the existing Mission API still exposes only preflight and reservation provisioning, not a 02B execute route. Workbench pairing remains disabled and has not been completed. The exact Writer report still returns `CI_NOT_FOUND` through its supported read-only report endpoint. The report identity discrepancy is a stop condition for probes or editorial execution until revalidation succeeds without changing the approved report/finding identity. No reservation, model call, passage disclosure, Writer write, or Workbench write has occurred under document 50.

## Runtime activation evidence — 2026-12-04

- `D:\tools\mc.bat status` reported all five core services healthy immediately before activation work.
- Worker was safely restarted through `D:\tools\mc.bat restart worker`. The managed process is healthy at `127.0.0.1:7317`; `/health` reports `harness_result_retention_enabled: true`. Its command line contains no key. The DPAPI ciphertext file is user-owned and its ACL is limited to the current user and SYSTEM; the configured result directory is empty. The first restart attempt stopped the old Worker but failed before start because this PowerShell host could not load `Set-Acl`; the launcher was corrected to use `icacls`, and the retry succeeded.
- Mission was changed from a manual launch to the managed lifecycle launcher using the authorized graceful stop/start. The new managed process is healthy at `127.0.0.1:8790`. `GET /api/harness/catalogue` confirms both Worker retention and Mission retrieval client configuration as ready. Live candidate preflight confirms the approved seven-item rubric and remains `dispatch_authorized: false`, `dispatch_started: false`.
- Live OpenAPI still has no HARNESS-02B execution action. The sub-objective is present in the domain but is not yet surfaced in the candidate preflight response; this remains a small API correction before claiming full D2 visibility.
- Mission's booted process has its recovery getter configured, but no production coordinator route calls it. The Worker retention synthetic recovery tests passed in isolation, not against a production result artifact.
- Read-only Worker preflight through Mission still reports `PROCEED_WITH_UNKNOWN_STATE`; both model routes have `UNKNOWN` authentication, availability, admissibility and quota. No probe was run.
- Workbench `/api/chapter-improve/config` still reports `enabled: false` because owner pairing is disabled. Normal interactive pairing has not yet been completed.
- The first `workbench.cmd --author-decisions` attempt failed because the wrapper treated the persisted `WORKBENCH_HOME` data directory as the repository/venv root. The wrapper now resolves the Python environment and working directory from `WORKBENCH_REPOSITORY`, leaving `WORKBENCH_HOME` as the data directory; `workbench.cmd --help` passed. The managed Workbench process was stopped safely, the pairing flow was opened in an agent PTY, and that session was ended without pairing; managed Workbench was restored and is healthy. Pairing remains an owner-controlled step because its one-use code must stay in the owner's interactive terminal.
- A full `mc status` initially surfaced a false Mission identity conflict: the healthy managed process had transformed from the PowerShell launcher to the exact configured `python -m mission_control --host 127.0.0.1 --port 8790` child under the same recorded PID. The lifecycle identity check now recognizes that exact child form. `D:\tools\mc.bat status mission` reports healthy/managed; no process was stopped for this correction.
- The approved Writer report lookup still returns `CI_NOT_FOUND`. No report substitution or re-analysis was performed.

The owner has approved the scoped operational activation in document 50. The previous “separate approval required” state in the historical preflight above is superseded for the specifically listed Mission integration, ACT-01–ACT-06, protected Worker retention, Mission/Worker restarts, Workbench interactive pairing, and Writer report revalidation. The plan’s rollback and stopping conditions still apply. Route probes remain conditional on preflight and editorial calls on successful probes.

## Writer evidence recovery — verified 2026-12-05

The owner supplied the bounded recovery authorization in [document 52](52-HARNESS-02B-WRITER-EVIDENCE-RECOVERY-AUTHORIZATION.md). The exact original Writer report was found in the configured Editing store and verified through Writer's live read API; its recorded ID, SHA-256, project fingerprint, 30-chapter corpus, approved Chapter 17 finding, passage lines, and source hash all match. The earlier “report absent from configured store” observation was caused by checking the unrelated Chapter Improvement store and is superseded. No successor audit or model call was made. Full evidence is in [document 51](51-HARNESS-02B-WRITER-REPORT-TRACE.md).

The Writer evidence gate is therefore resolved. Work Outcome authorization and reservation records, including any genuine owner approval transaction, are still unprovisioned; Workbench pairing is still disabled. These must be handled through the supported operational interfaces before the two approved passage-free probes. The four editorial calls remain conditional on successful probes and complete preflight. The six-call maximum, `$3.00` reservation plan, `$5.00` ceiling, no retry/fallback, no manuscript change, and no commit/push restrictions remain in force.

## Work Outcome setup check — 2026-12-05

Read-only checks initially found zero Harness episodes and proposals. Under document 52, Mission's supported policy API set only project `harness` to `reconstruct` for 30 days. The bounded deterministic reconstruction completed as run `d76e03cbda644c41`: 5 episodes, 30 associations, zero model calls and zero cost. Four are session chains and one is unresolved activity; none has the exact current HARNESS-02B objective. No proposal, owner approval event, reservation or Work Envelope was fabricated.

OpenAPI inspection confirms there is no supported direct episode/objective creation operation. Episodes are created from observed session evidence; the available deterministic objective extractor only proposes an inferred objective for `task` episodes. The evidence-backed Harness episodes are `chain`/`unresolved`; `/api/work-intent/objectives` is read-only, and the corrective proposal API requires existing episode findings. Therefore the exact authorized investigation cannot yet be provisioned through currently supported operations. This is a material implementation prerequisite, so do not pair Workbench, reserve funds, run probes or dispatch editorial calls until an authorized supported creation path is available. Semantic/scheduled evaluation remains disabled.

The live Mission coordinator's Writer evidence adapter was corrected to call Writer's supported Editing chapter API and verify the report ID/fingerprint plus the exact current chapter source/finding binding. This keeps the report gate fail-closed and does not dispatch a Worker call. Mission restarted healthy/ready as PID `51996`. Its operational status remains dispatch-disabled pending Work Outcome approval, envelope/reservations, route qualification, and a subsequent qualified preflight; no probe was run to force that gate.
# HARNESS-02B prospective provisioning outcome — 2026-12-05

The owner authorized this bounded Mission implementation under document 53. The exact Chapter 17 objective, Writer report/finding/source binding and canonical candidate-only scope are now stored in a separate prospective Work Outcome episode. Its proposal is `ready_for_review` with an explicit human decision still required. It has not been approved, enveloped or reserved. Five evidence-derived reconstructed episodes are retained as history and remain distinct.

Mission is healthy after the authorized restart. The exact Writer Editing report and Mission's registered source preflight both revalidated successfully. Focused tests: 39/39; cross-application fixture: 4/4. There have been zero model calls and `$0.00` spend. Workbench pairing remains `owner_action_required`; Worker route qualification and six-operation reservations are not recorded; dispatch remains disabled. See document 54 for identifiers, evidence and the exact owner action.
