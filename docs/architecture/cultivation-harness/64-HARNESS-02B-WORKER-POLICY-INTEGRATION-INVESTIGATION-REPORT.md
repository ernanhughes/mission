# HARNESS-02B — Worker policy integration investigation

**Recorded:** 2026-12-05  
**Authority:** Read-only commission preserved in [document 63](63-HARNESS-02B-WORKER-POLICY-INTEGRATION-INVESTIGATION-COMMISSION.md).  
**Disposition:** Investigation complete. No implementation or further Worker request is authorized by this commission.

## Executive finding

The immediate Luna failure was caused by Mission submitting the passage-free Luna probe under Worker policy `harness.cultivation.evaluator` **without the prior model-family evidence that this policy requires**. Worker did exactly what its configured policy specifies: it returned `BLOCKED / NOT_STARTED_POLICY_BLOCKED` before any provider attempt. This does not establish that Luna is unavailable.

Mission has the exact successful DeepSeek Worker result and usage record available as prior evidence. The digest-bound response contains canonical model identity `opencode-go/deepseek-v4.1-flash`, family `deepseek`, and `family_source=verified_mapping`. However, Mission's current recovered-probe validator does not validate or expose those family fields. It is **not yet admissible as `worker_prior` under the current Mission checks**. The existing Worker contract accepts prior context through `metadata.worker_prior`, and Mission's ordinary independent-evaluation request already builds it from a validated generator result. The narrowest correction is therefore to extend recovered-evidence validation to verify that family identity, then derive `worker_prior` only from that validated persisted result and bind it into the Luna probe request. This preserves the evaluator independence rule and avoids changing Worker policy. The probe must also validate Luna's returned observed family and independence result before qualifying the route.

Mission's outcome classification is a separate defect. Worker’s structured result explicitly establishes a pre-provider policy block, but Mission treats all unsuccessful Worker responses as response failures and labels the execution `outcome_unresolved`. Current Work Outcome code has no supported terminal reconciliation/release path for a claimed pre-dispatch block. Correcting that classification must remain separate from permission to retry or release budget.

## Scope and live operational status

This was a source and record inspection only. No source implementation, Worker policy, database record, reservation, service process, or manuscript was changed. No tests or provider calls were run.

At **2026-12-05 11:52 UTC**, the read-only `D:\tools\mc.bat status` check reported Worker, Writer, Workbench, Alive and Mission all stopped with no matching listener; PostgreSQL remained listening in check-only status. Mission’s HTTP status endpoint refused the connection. No service was restarted, per the commission.

Document 55 records the original reservation expiry as `2026-12-05T03:08:16Z`; it has passed. The prior live status in document 62 confirmed the six-operation plan before expiry. Because Mission is now stopped, this investigation could not re-read reservation rows. The last recorded state for Luna is the claimed reservation attached to `outcome_unresolved`; the four editorial reservations were then reserved. Do not treat the earlier plan-presence flag as proof that any reservation remains dispatchable.

## Source-based policy trace

### Worker contract

- `C:\Projects\worker\worker.models.yaml` defines `harness.cultivation.evaluator` as a private, single-route Luna reviewer policy with one attempt, `prefer_distinct_family_from: prior`, and `require_independent_family: true`.
- In `C:\Projects\worker\src\models\runtime\engine.ts`, Worker extracts prior families from `PriorModelIdentity`. Before provider preflight or execution, the runtime returns `independence_unavailable` with `NOT_STARTED_POLICY_BLOCKED` when independence is required and no prior family is supplied. The recorded Luna result matches this branch: no provider attempts, no provider events and zero latency.
- `C:\Projects\worker\src\executors\model.ts` reads `metadata.worker_prior` and passes it to the model runtime. The public Work request allows metadata as an object; this path needs no new Worker request field or generic runtime capability.
- `C:\Projects\worker\src\models\runtime\types.ts` defines prior identity as optional families, model IDs, routes and execution IDs. The runtime's independence decision is based on **family**. A different model ID or provider alone is not what this policy proves. It does not establish organizational, statistical or execution-context independence.
- `C:\Projects\worker\tests\multimodel-routing.test.ts` already tests that required independence blocks without prior families and that the Work executor passes prior context to the runtime. These are deterministic contract tests; they were inspected, not run.

### Mission request construction and available evidence

- `backend/mission_control/harness_runtime.py::run_probes` pins Luna to the evaluator route and policy, builds a one-attempt synthetic JSON probe, then posts it to Worker. Its metadata has no `worker_prior` field. The failure is therefore predictable from the current Worker policy.
- `backend/mission_control/harness_cultivation.py::build_independent_evaluation_request` already validates the successful generator result's observed identity and verified family, then builds `worker_prior` with its exact canonical model ID and family. This establishes Mission's existing provenance pattern for later candidate evaluations.
- The recovered DeepSeek evidence is bound to the exact authorized request, route, policy, canonical observed ID, Worker execution, usage-call record, settled Mission claim, freshness, and reconciliation digests. Its raw observed identity includes `opencode-go/deepseek-v4.1-flash`, family `deepseek`, and source `verified_mapping`; the current probe-recovery validator does not check the latter two fields. Add that check before using them as prior evidence. The original DeepSeek operation must remain reused; it must not be redispatched.
- Worker maps the pinned Luna model `opencode-go/gpt-6-luna` to family `gpt`. Mission's existing `validate_independent_evaluation` requires an observed `gpt` family from a verified mapping and rejects a family that appears in `worker_prior`. The intended relationship is therefore DeepSeek → distinct GPT family. A route probe can test route execution and this family distinction, but it does not prove evaluation quality.

### Diagnosis of the four candidate explanations

1. **Mission selected an inappropriate policy:** not the primary cause under the approved experiment's purpose. Luna is explicitly pinned to the existing evaluator route/policy, and this policy is also the only qualified private Luna route/policy pair. The route probe was intended to establish that this evaluator route is admissible for the following distinct-family evaluations.
2. **Mission omitted legitimate prior-family evidence:** **confirmed immediate cause.** The recovered DeepSeek execution supplies legitimate, digest-bound `deepseek` evidence, and Worker already supports receiving it.
3. **Worker conflates route qualification with independent editorial evaluation:** there is a semantic overlap because the route probe reuses an evaluator policy. In this experiment, requiring the same distinct-family relationship as the upcoming evaluations is defensible and useful; it does not require weakening that policy. If route qualification is later defined as mere provider reachability with no prior-stage semantics, a separate restricted policy is a viable alternative.
4. **The policy contract cannot support the intended operation:** not established. The existing contract supports it when Mission supplies a verified `worker_prior`. It also supports adding a distinct restricted policy if the programme decides a route probe should be independent of evaluator semantics.

## Alternatives

| Alternative | Assessment |
| --- | --- |
| **A. Supply verified DeepSeek prior evidence** | **Recommended.** Smallest correction, using the existing Work request metadata and Worker policy. Mission must derive the prior only from the validated settled result, never from a caller field or unverified label. Require the Luna response to show the exact canonical route, verified `gpt` family, `distinct_family_observed` against `deepseek`, one attempt, and the exact passage-free output. This qualifies bounded route execution and family distinction, not editorial quality. |
| **B. Add a distinct passage-free qualification policy** | Appropriate if the product definition says route qualification must test reachability without the reviewer-independence condition. It needs a new exact private one-route/no-fallback Worker policy, Mission authorization/catalogue changes, and policy/result tests. Worker retention currently allowlists only generator and evaluator pairs (`src/core/harness-result-retention.ts`, `docs/HARNESS-RESULT-RETENTION.md`); a new eligible route would require an explicit retention decision and tests. More change than Alternative A. |
| **C. Relax the evaluator policy** | **Reject.** Setting `require_independent_family` false would weaken a safeguard for real editorial evaluations and would not by itself establish the distinct-family requirement enforced by Mission. |

The direct source evidence supports Alternative A. No model or provider test is needed to establish that the current block was a deterministic missing-input condition.

## Mission outcome and reservation assessment

### Existing result contract

Worker's result contract already distinguishes a normal execution failure from a policy block before execution: the Luna result is `BLOCKED`, `model_execution.status=BLOCKED`, `execution_state=NOT_STARTED_POLICY_BLOCKED`, with `attempts=[]` and no provider events. The live Worker response for `wrq_cc9cc1c1d6d046629a5b2a8549498f4d` also has error `independence_unavailable`, execution `e9ef2069-c7c3-4d7e-af0b-8aab4cfd320a`, and no usage-call record. Empty usage alone is not proof; the explicit Worker state and empty attempt/event arrays are the operative evidence under the current local Worker contract.

Mission's `validate_harness_probe_worker_result` accepts only `AWAITING_ACCEPTANCE` with a successful execution and exact probe output. The probe runner sends every validation error—including the structured `BLOCKED / NOT_STARTED_POLICY_BLOCKED` result—to `mark_harness_worker_outcome_unresolved(stage="worker_response")`. That method's own documentation describes ambiguous dispatch/response interruption, so the current result is more specific than the Mission status allows. The report's route failure did not prove that the outcome was ambiguous; it preserved the operation conservatively.

### Supported reconciliation today

- `record_harness_worker_output` accepts successful output evidence and moves the execution to `worker_completed`.
- `settle_harness_cultivation_reservation` requires a matching successful Worker output/cost record and only then settles the claim.
- `record_harness_worker_reconciliation_event` is restricted to the specifically authorized, already settled original DeepSeek result and its usage record; it cannot represent a pre-dispatch block.
- `revoke_harness_cultivation_reservation` only releases an item still in state `reserved`; it rejects a `claimed` reservation.
- `WoExecutionLink.status` is stored as a string, but there is no existing supported transition/API for a typed Worker policy-block disposition or releasing its claimed reservation. Do not infer that a string column means such a transition is safe or implemented.
- Reservation provisioning is immutable per proposal: an existing identical plan returns the original records (and expiry); a changed plan returns `conflict`. The current operational gate expects exactly six operation entries. A successor attempt cannot be added through the existing provisioning method without designing a bounded, append-only plan-successor/attempt-slot contract.

### Narrow recommendation

Recognize only a fully correlated Worker result whose schema/request ID match, status is `BLOCKED`, execution state is `NOT_STARTED_POLICY_BLOCKED`, execution status is `BLOCKED`, provider attempts and events are empty, and policy/error match the request. Persist the result digest and exact decision evidence as a typed terminal pre-dispatch disposition. Keep the original unresolved marker in history; do not rewrite it as if it never occurred. This disposition must not settle or release money, reopen the same submission, authorize a retry, or enable editorial work by itself.

Under a later explicit owner authorization, a separate reservation reconciliation could release the unused claimed allocation **only after** validating the exact blocked result and binding it to the claim. Any successor attempt must use fresh submission/correlation identities and an append-only successor slot, remain within the owner-approved investigation ceiling, and be gated by a separate authorization. Until then, retain the claim and treat the old reservation plan as expired.

## Recommended implementation scope for a later authorization

1. In `backend/mission_control/harness_runtime.py`, make validated recovered DeepSeek identity available as a `PriorModelIdentity` and include it as `metadata.worker_prior` only in the Luna request. Preserve the existing request ID, exact route/policy, private data policy, token/output/time bounds, one attempt, no fallback, reservation and authority checks.
2. Strengthen Mission's probe-result validation for the Luna route: exact requested and observed canonical ID, `gpt` family and `verified_mapping`, `independence.required=true`, `distinct_family_observed`, exact `deepseek` prior family, zero fallback, one successful attempt, and the exact synthetic schema.
3. Add a fail-closed Mission disposition path for Worker-confirmed pre-provider policy blocks, retaining immutable request/result digests and the original unresolved event. Do not classify response loss or a provider-started failure as pre-dispatch blocked.
4. Design a bounded reservation-plan successor for the expired/claimed Luna operation. Preserve all prior reservation and execution records; distinguish logical operation slot from attempt ID; allow at most one owner-authorized successor; prove `$3.00` total active allocation and `$5.00` hard ceiling; never release a claim automatically. Existing provisioning cannot perform this.
5. Keep Worker evaluator independence enabled. No Worker policy change is recommended for Alternative A. No Workbench or Writer change is needed for these corrections.

No steps above were implemented in this investigation.

## Focused deterministic verification plan

Run only the short affected suites after a later implementation is authorized; do not run the long cultivation lifecycle suite as routine verification.

- **Worker prior contract:** extend the relevant focused `tests/multimodel-routing.test.ts` and model executor tests to show exact `metadata.worker_prior` reaches the runtime; absent prior remains `NOT_STARTED_POLICY_BLOCKED`; verified distinct DeepSeek→GPT proceeds; same-family DeepSeek→DeepSeek blocks before provider dispatch. No test should relax the production evaluator policy.
- **Mission recovered-prior binding:** add tests that accept the exact digest-bound recovered DeepSeek result and reject stale, wrong-request, wrong-route, changed-usage, unknown-family, unverified-family, altered-model, and missing-reconciliation evidence before constructing a Luna request.
- **Mission Luna response:** test exact canonical requested/observed IDs, `family=gpt`, `family_source=verified_mapping`, expected prior `deepseek`, `distinct_family_observed`, one attempt, no fallback, and strict `{"probe":"ready"}` output; reject a same-family, missing or contradictory identity.
- **Pre-dispatch disposition:** test correlated `NOT_STARTED_POLICY_BLOCKED` evidence is retained as a terminal policy block; provider-started failures and transport loss remain unresolved; mismatched request/execution IDs, non-empty attempts/events, or unsupported states cannot be reclassified.
- **Reservation successor:** test claimed allocations cannot be released without matching typed block evidence and human authority; released slots can have at most one fresh successor; old IDs remain immutable; concurrent/duplicate successor requests cannot reserve twice; active total never exceeds `$3.00` and investigation total never exceeds `$5.00`.
- **Restart/re-entry:** after an authorized Mission restart, recovered DeepSeek is reused once, no duplicate DeepSeek dispatch occurs, and a terminal block cannot be resumed without a distinct approved successor identity.

Tests above are proposals, not executed results.

## Future operational authorization package

A future owner decision should separately authorize implementation and any operational action. The prior authorization has reached its stop condition and the reservation expiry has passed.

### Proposed bounded implementation authorization

- Mission files: state-aware evidence handoff/result validator in `harness_runtime.py`; typed pre-dispatch disposition and bounded reservation successor in `work_observation/envelopes.py` and any required schema/API consumer tests.
- Worker: no policy/config change for Alternative A. Continue using the exact private `harness.cultivation.evaluator` → `default_luna_go` pair with independence required.
- Tests: only the focused deterministic cases above; no live provider call, service restart, reservation mutation or manuscript content.
- Service: Mission restart only after authorization, required focused tests passing, and pre-restart status capture. No Worker restart unless its source/config is separately changed and approved.

### Proposed separate route-only operational tranche

- Purpose: one passage-free Luna attempt under the corrected request, using the recovered exact DeepSeek evidence as `worker_prior`; it tests pinned route execution and distinct mapped family only.
- Inputs: proposal `wp:prospective:c7c59fc9e738641141b4bc78` v1, envelope `we:44ccc3ebd17749fa`, objective `How to recover from failures`, exact Chapter 17 source binding and current Writer report must all be revalidated. Revalidate the original result digests and verified DeepSeek family at dispatch time; stop if expired or unavailable.
- Existing Luna operation: `wrq_cc9cc1c1d6d046629a5b2a8549498f4d` remains a historical Worker policy block and Mission unresolved execution `wx:hc:d58599df092bc67ce3530f71b608f622`. Do not reuse its submission, claim or expired reservation. Any terminal reclassification, release, or successor reservation must be explicitly named in the owner decision and performed by the authorized bounded mechanism.
- Reservation: explicitly authorize a successor plan within the original `$3.00` operation allocation and `$5.00` ceiling. Reuse the settled DeepSeek evidence without a reservation or dispatch; reserve at most `$0.50` for the one Luna attempt. The four editorial slots together require at most `$2.00` if they are separately authorized and later qualify. Do not use the unused `$2.00` investigation headroom.
- Attempt and cost limits: at most one new Worker submission for Luna, one provider attempt, max input 256 tokens, max output 64 tokens, 90-second timeout, private data, exact JSON schema, no retry/fallback. Worker ledger submissions are tracked separately from provider attempts: the historical Luna submission was blocked with zero provider attempts. State both counts explicitly in the owner's authorization.
- Success: correlated Worker result `AWAITING_ACCEPTANCE`; `SUCCEEDED`; exact canonical Luna identity; verified mapped `gpt` family distinct from verified `deepseek` prior; exactly one attempt; exact output; durable Mission evidence and reservation settlement without claiming invoice cost.
- Stop: any missing/stale evidence, expired approval/envelope, missing/contradictory prior identity, policy block, provider error, timeout, response loss, extra attempt, budget mismatch or unresolved outcome. No second Luna submission.
- Disclosure: this tranche is passage-free. **It authorizes no manuscript text, generation, evaluation, Workbench admission or Writer validation.** Those four calls must remain a separate explicit decision with the exact source span, routes, disclosure policy, reservation and cap stated.

For a complete future experiment, the owner must explicitly decide whether to authorize the four conditional editorial calls after the successful route gate. Under the six-provider-attempt maximum, the count would be one original successful DeepSeek probe plus at most one new Luna probe, one generation and three evaluations. This means at most five future provider-invoking Worker submissions; together with the two historical Worker request IDs (one successful DeepSeek and one pre-provider-blocked Luna), the ledger would contain at most seven request IDs. The past policy-blocked Worker submission remains separately reported and is not mislabelled as provider inference. The route-only tranche by itself authorizes just one new Worker request ID.

## Conclusion

The primary fix is Mission request construction: provide the genuine recovered DeepSeek family through Worker's supported `worker_prior` metadata and validate Luna's observed independent family. Do not weaken the evaluator policy. A second narrow correction is required so Mission can represent a confirmed pre-provider policy block without confusing it with transport ambiguity; reservation release or replacement must remain separately authorized. The expired immutable plan and stopped services now preclude operational continuation until a new explicit scope is approved and the prerequisite lifecycle work is completed.
