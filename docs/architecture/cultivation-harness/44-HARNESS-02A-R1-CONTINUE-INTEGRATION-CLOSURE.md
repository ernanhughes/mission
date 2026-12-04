# **HARNESS-02A-R1 — Integration qualification review**

**Verdict: Accept Priority 1 within its demonstrated scope. Accept the fail-safe ambiguous-outcome mechanism. Continue the remaining implementation under document 41.**

This is particularly valuable progress because the cross-application fixture discovered actual defects that the earlier mocked integration tests did not expose.

We are now learning through the implementation of the harness, which was one of our original objectives.

## **1. Current programme position**

| Capability                                 | Disposition                           |
| ------------------------------------------ | ------------------------------------- |
| Project understanding                      | Implemented                           |
| Authoritative book purpose                 | Confirmed                             |
| Typed execution contracts                  | Implemented                           |
| Durable submission claim                   | Implemented and bounded qualification |
| Budget claim and settlement                | Implemented                           |
| Production reservation provisioning        | Outstanding                           |
| Mission → Writer → Workbench compatibility | **Bounded PASS**                      |
| Writer receipt persistence                 | Demonstrated                          |
| Workbench proposal persistence             | Demonstrated                          |
| Ambiguous execution handling               | Bounded PASS                          |
| Successful Worker result recovery          | Outstanding                           |
| Independent evaluation lifecycle           | Outstanding                           |
| Persistent outcome learning                | Outstanding                           |
| Final independent review                   | Outstanding                           |
| HARNESS-02B                                | Not authorised                        |

Focused combined tests

# **37/37**

22.19 seconds

Model expenditure

# **$0.00**

Deterministic qualification

## **2. What the integration experiment teaches us**

The newline and paragraph identity problems are excellent examples of something we should discuss in *Harness Engineering From First Principles*.

Two applications can understand the same asset differently without either application being incorrect.

One authoritative asset, multiple legitimate representations.

The new Mission adapter explicitly normalizes the Workbench paragraph and checks that it matches the Writer-validated span.&#x20;

Pasted text(10).txt



Workbench then verifies the exact parsed paragraph identity rather than incorrectly applying a fingerprint normalization convention belonging to another receipt policy.&#x20;

Pasted text (2)(3).txt



This gives us a general architectural principle:

> A harness should coordinate application representations without unnecessarily replacing them with a single universal representation.

The applications retain their specialist knowledge. The harness establishes the relationship between them.

## **3. Additional source-review observations**

Having reviewed the supplied Mission and Workbench implementations, I see four focused issues worth addressing within the remaining work.

| ID        | Observation                                                    | Recommended treatment                                   |
| --------- | -------------------------------------------------------------- | ------------------------------------------------------- |
| CH-R1-F11 | The durable dispatch claim precedes final request construction | Prepare the request before claiming dispatch            |
| CH-R1-F12 | Evaluation currently operates on one alternative per request   | Reconcile invocation count and budget                   |
| CH-R1-F13 | Workbench admits only `not_run` evaluation provenance          | Extend with verified assessment binding                 |
| CH-R1-F14 | Learning retrieval remains a Markdown-based lookup             | Complete outcome persistence before expanding retrieval |

### **F11 — Claiming execution too early**

The coordinator obtains its durable dispatch claim and subsequently reads the learning record and constructs the Worker request.&#x20;

Pasted text(10).txt



Request construction can fail, for example because the prompt exceeds its estimated input allowance.

That creates a potential situation where a reservation is claimed even though no Worker request was dispatched.

We should distinguish:

- Known preparation failure before dispatch.
- Dispatch initiated.
- Dispatch outcome unknown.

Where feasible, complete deterministic request preparation before acquiring the irreversible dispatch claim, then revalidate authorization and relevant source identity at the claim boundary.

This is a focused lifecycle correction, not a reason to redesign the execution system.

### **F12 — Evaluation cost and invocation count**

The current evaluator builder accepts one candidate and binds the assessment to that candidate's exact digest.&#x20;

Pasted text(10).txt



The generation contract produces three alternatives.

Consequently, we must decide whether to use:

| Strategy                                            | Generation calls | Evaluation calls | Total |
| --------------------------------------------------- | ---------------- | ---------------- | ----- |
| Evaluate each alternative separately                | 1                | 3                | 4     |
| Evaluate all alternatives together                  | 1                | 1                | 2     |
| Evaluate one deterministically selected alternative | 1                | 1                | 2     |

These totals exclude synthetic route qualification and any corrective invocation.

For the first experiment, I would prefer **independent evaluation of each alternative separately**, provided the resource and authorization plan is updated accordingly.

The individual evaluations would provide stronger evidence about the quality of each alternative and preserve the existing digest-bound contract.

There is little justification for introducing a more complicated batched evaluator merely to save a fraction of a cent in estimated allowance-equivalent costs.

### **F13 — Workbench evaluation provenance**

Workbench currently accepts only `not_run` as its independent evaluation state, and its stored assessment reference is always empty.&#x20;

Pasted text (2)(3).txt

Pasted text (2)(3).txt



This is appropriate for the current implementation.

The next step should allow Workbench to present a genuinely retained assessment linked to the exact candidate, without suggesting that an evaluation constitutes author approval.

# **4. Finish Worker recovery without overengineering**

I support the implemented `outcome_unresolved` state.

We should now add the smallest appropriate Worker-owned result-retention capability.

Worker should not become a permanent repository of private prompts and responses.

Its responsibility is to retain the result sufficiently long for the authorized workflow to recover and transfer the durable domain artifacts to their appropriate owners.

Writer and Workbench already have their own persistence mechanisms. We should exploit those.

## **5. Next implementation instruction**

There is no need for another numbered commission. Continue document 41 with the following focused supplement.

# HARNESS-02A-R1 — Continue operational integration closure

## Direction

Accept document 42's cross-application integration qualification within its bounded synthetic scope.

Accept document 43's durable ambiguous-outcome mechanism within its demonstrated scope.

HARNESS-02A-R1 remains open.

Continue the existing commission and document 41. Do not repeat completed architecture work or introduce another programme stage.

## 1. Complete Worker result recovery

Implement the smallest Worker-owned, opt-in result-retention mechanism suitable for the cultivation workflow.

Inspect and reuse existing Worker artifact mechanisms wherever possible.

Do not create a competing execution ledger.

Specify a bounded retention policy covering:

- Eligible execution types.
- Explicit retention opt-in.
- Authorized request and operation identity.
- Access boundary.
- Exact result identity and integrity.
- Maximum artifact size.
- Retention duration and capacity.
- Expiration and deletion.
- Exclusion of unnecessary prompts and unrelated output.

Retain only the information required to recover the authorized result and reconcile its usage evidence.

Do not enable global private-result retention.

Use synthetic results to demonstrate recovery after Worker process-state loss.

Demonstrate subsequent Writer and Workbench continuation without another inference request.

Preserve the outcome_unresolved state when recovery is impossible.

No automatic redispatch of ambiguous operations.

## 2. Correct the preparation and dispatch boundary

The current coordinator obtains a durable dispatch claim before loading learning context and constructing the final Worker payload.

Review this ordering.

Complete deterministic request preparation before claiming dispatch wherever feasible.

At the claim boundary, revalidate the necessary authorization, reservation and source identity.

Distinguish:

- Preparation failed before dispatch.
- Dispatch claimed.
- Dispatch initiated.
- Successful result retained.
- Outcome unresolved.
- Downstream continuation.

Use existing execution states where appropriate.

Add focused tests proving that a deterministic request-building failure cannot unnecessarily consume or strand an execution reservation.

Do not weaken duplicate-dispatch prevention.

## 3. Complete independent evaluation

Connect the existing independent evaluator builder to the cultivation lifecycle.

Prefer evaluating each of the three generated alternatives separately for the initial investigation, subject to resource-plan verification.

Reuse the existing digest-bound evaluator contract rather than redesigning it unnecessarily.

Preserve:

- Exact candidate identity.
- Verified observed generator family.
- Distinct evaluator family.
- Educational objective and rubric.
- Evaluation request and result identities.
- Separate authorization and reservation consumption.
- Durable assessment evidence.

Validate the returned evaluator's actual execution identity and successful result before accepting its assessment.

Use synthetic Worker responses for all qualification.

Extend Workbench provenance to represent verified assessment references and explicit evaluation states.

Keep evaluation separate from author approval.

Retain unsuccessful, mixed and negative assessment results.

Update the investigation invocation count and proposed reservation plan. The earlier four-invocation proposal must not silently authorize additional calls.

Remain within the existing $5 investigation ceiling.

No actual evaluation inference.

## 4. Production authorization and reservation provisioning

Complete the outstanding server-owned authorization provider and reservation-provisioning mechanism.

Reuse existing Mission Work Outcome records and budget controls.

Implement the minimum operational interface required to create an exact-scope authorization following a genuine owner decision.

Qualify it using isolated synthetic records.

Verify atomic cumulative commitment, duplicate claims, expiry, revocation, settlement and missing-gate refusal.

Do not create an actual HARNESS-02B approval or production reservation.

## 5. Workflow outcome learning

Persist a new evidence-linked synthetic workflow outcome using the appropriate existing domain-owned mechanism.

Bind the outcome to:

- Project and purpose.
- Objective.
- Execution identity.
- Candidate and source identities.
- Validation and independent assessment.
- Resource evidence.
- Recovery status.
- Author decision state.
- Architectural lesson.

Demonstrate subsequent retrieval using matching project and objective context.

An unrelated objective must receive no outcome context.

Clearly distinguish synthetic qualification from genuine editorial experience.

Avoid implementing a new general-purpose memory or knowledge system.

## 6. Extend the existing integration fixture

Extend the qualified Mission → Writer → Workbench fixture to exercise the newly connected lifecycle stages.

Reuse the existing temporary repositories, databases and application homes.

Preserve all LF/CRLF, Unicode, newline, ambiguity and unchanged-source assertions.

Add successful-result recovery, evaluator evidence, budget settlement and learning persistence.

Where components remain synthetic, label them explicitly.

Do not describe synthetic validation-engine responses as real editorial quality evidence.

## 7. Final review and closure

Obtain a focused independent review of the remaining engineering gates once implementation is complete.

Reconcile findings CH-R1-F01–F10 and the four supplementary observations:

- CH-R1-F11: preparation before durable dispatch claim.
- CH-R1-F12: evaluator invocation count and resource plan.
- CH-R1-F13: Workbench assessment evidence binding.
- CH-R1-F14: workflow outcome persistence.

Do not reopen accepted findings without concrete new evidence.

Update documents 38–43, or their existing successor records, the current handoff and operational decision package.

Produce a consolidated closure report.

Distinguish engineering qualification from live operational qualification.

## Restrictions

No live model inference.

No manuscript disclosure.

No production approval or reservation.

No production Writer or Workbench writes.

No service restart or deployment.

No author-pairing bypass.

No canonical manuscript modification.

No unrelated programme changes.

No commit or push.

Preserve all concurrent repository changes.

The next milestone remains HARNESS-02A-R1 engineering closure and an actionable HARNESS-02B owner decision.

Do not initiate another broad readiness cycle.

## **6. The book is benefiting from the engineering**

We should add these discoveries to the existing engineering feedback packet.

| Discovery                                           | Book principle                           |
| --------------------------------------------------- | ---------------------------------------- |
| Separate application text representations           | Semantic interoperability                |
| Actual integration exposes missed defects           | Limits of mocked contracts               |
| Durable claims precede execution                    | Execution identity and state transitions |
| A digest cannot reconstruct an artifact             | Evidence versus recoverability           |
| Unknown outcomes retain reservations                | Conservative resource governance         |
| Independent evaluation needs separate authorization | Governed intellectual work               |
| Pending proposals survive process loss              | Durable domain ownership                 |

These are useful, concrete contributions to harness engineering.

**We are building a harness that not only executes intelligent operations but understands the state, evidence, ownership and consequences of those operations.**

That is much closer to our original cultivation vision.

My assessment is based on documents 42 and 43 and the supplied Mission and Workbench source. I have not independently executed the 37 tests or inspected the complete Worker retention implementation. The proposed per-alternative evaluation strategy is a recommendation, not an authorized change to the investigation's invocation allowance. HARNESS-02B remains unauthorized.