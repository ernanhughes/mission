# CULTIVATION-HARNESS-02A-R1 — Complete the Operational Cultivation Path

## Objective

Complete the missing operational foundation identified by HARNESS-02A.

The next deliverable must be a working, independently reviewable cultivation path capable of executing the first bounded book-improvement workflow.

Do not undertake another general architectural exercise.

Do not activate unrestricted production execution.

## 1. Governing materials

Read:

- The HARNESS-00 and HARNESS-01 architecture package.
- `23-HARNESS-02-COMMISSION.md`.
- `24-HARNESS-02A-IMPLEMENTATION.md`.
- The current Mission Harness API and frontend.
- Existing Worker execution and routing contracts.
- Existing Writer editorial candidate, validation and evidence mechanisms.
- Existing Workbench review and manuscript-application mechanisms.

Preserve accepted ownership boundaries and reuse existing functionality.

## 2. Book purpose contract

Prepare a versioned book-specific purpose contract for Harness Engineering From First Principles.

Use the supplied proposed Book Purpose Contract as the basis.

Identify any existing book-intent or manuscript-objective mechanism that can represent it.

Do not misuse SoftwareCharter to represent book intent.

Avoid unnecessary database or schema changes.

Until owner confirmation is recorded, retain the purpose as proposed rather than authoritative.

Once confirmed, the purpose must be available to the cultivation workflow with explicit provenance, revision and authority.

## 3. Select candidate editorial work

Inspect the existing Writer report:

`edit-20261204T005824203220Z-2fddb251c810`

Verify that its source fingerprint and chapter revisions remain current.

Review the five high-priority signals and relevant medium-priority signals.

Do not assume these signals identify genuine editorial defects.

Produce a shortlist of three suitable cultivation candidates.

For each, provide:

- Chapter identity and title.
- Relevant learning objective.
- Exact Writer signal.
- Bounded source passage.
- Explanation of the potential editorial problem.
- Supporting technical or editorial evidence.
- Proposed improvement objective.
- Evaluation criteria.
- Estimated context and output size.
- Risks of changing the passage.

Prefer a finding that tests harness-engineering knowledge rather than merely shortening a sentence.

Present a recommended candidate for author selection.

Do not modify the manuscript.

## 4. Implement the missing cultivation execution path

Retain the existing H6 free/local-only execution path and its restrictions.

Do not broadly relax the generic `/api/harness/executions` authorization rules.

Investigate the smallest appropriate extension or separate typed capability for book cultivation.

The request must bind:

- Project identity.
- Confirmed purpose revision.
- Chapter identity.
- Exact source fingerprint.
- Writer report identity.
- Finding identity.
- Approved source passage.
- Objective.
- Evaluation rubric.
- Allowed effects.
- Authorized model route.
- Data policy.
- Resource limits.
- Authorization identity.
- Submission and correlation identities.

Use existing Work Outcome envelopes and Worker contracts wherever possible.

Do not trust caller-supplied actor text or an authorization note alone as proof that an action is authorised.

Ensure the server resolves or verifies the relevant authoritative identities and approved scope before dispatch.

Unknown, stale, conflicting or missing scope must fail closed.

## 5. Candidate-only execution

Prefer a text-in, structured-candidate-out workflow.

The model should not require unrestricted filesystem access to produce an editorial proposal.

Where possible:

1. Deterministic application code resolves the approved passage.
2. Worker receives only the authorized context.
3. Worker returns a structured proposed replacement.
4. Deterministic code validates its shape and source identity.
5. Writer retains the isolated candidate.
6. Workbench exposes the candidate for author review.

Reuse existing Writer candidate handling, editorial validation and Workbench integration.

If an isolated filesystem workspace is genuinely required, establish and test its effective read/write boundaries.

A directory naming convention alone is not isolation.

Canonical manuscript mutation must remain impossible through the candidate-generation path.

Test protection against stale fingerprints, incorrect source paths, unauthorized replacements and attempted writes outside the approved candidate boundary.

## 6. Durable candidate and evidence retention

Investigate the current Worker output-retention limitation.

The existing Mission artifact projection may lose access to raw output after a Worker restart.

Do not introduce a competing Worker execution ledger.

Determine the correct existing owner for the durable editorial candidate.

Persist the minimum necessary evidence through existing domain mechanisms:

- Candidate identifier.
- Original source identity.
- Proposed replacement.
- Output digest.
- Worker request identity.
- Work Outcome envelope identity.
- Validation results.
- Evaluation.
- Author decision.
- Learning record.

Demonstrate that a completed candidate remains available after simulated loss of transient Worker results.

Do not restart production services merely to test persistence.

## 7. Correct frontend outcome handling

Correct the distinction between known pre-dispatch rejection and genuinely ambiguous execution outcomes.

Specifically:

- `HARNESS_02B_REQUIRED` is a known rejection before dispatch.
- `DUPLICATE_SUBMISSION` requires inspection of the existing submission.
- `WORKER_OUTCOME_UNKNOWN` requires reconciliation before another dispatch.
- Transport failures must be handled according to the actual dispatch boundary.

Do not treat every HTTP 409 response as equivalent.

Use structured error codes where available.

Add focused tests.

## 8. Project identity

Inspect the use of `_canonical_project_key`.

Repository basename normalization may be acceptable for display or historical correlation but must not silently collapse distinct registered projects into the same authorization identity.

Check for collisions in representative project identifiers.

Use stable authoritative registered project identities for cultivation authorization.

Preserve compatibility with existing project history where safe.

Do not undertake an unrelated system-wide identity redesign.

## 9. Worker route qualification

The previous read-only availability query did not establish current model availability.

Investigate why the discovery result was empty.

Distinguish:

- Catalogue configuration.
- Provider discovery.
- Account or subscription availability.
- Runtime health.
- Current quota.
- Data policy.
- Task-specific route qualification.

Inspect the established Worker execution paths and prior retained route evidence.

Consider suitable local, free and subscription routes in accordance with the existing model-routing policy.

Do not bypass Worker.

Do not silently enable external fallback.

Prepare a bounded synthetic editorial proposal probe containing no manuscript or confidential project content.

Before executing the probe, present the exact route, data policy, maximum invocation count, input/output bounds and estimated cost for explicit approval.

No model inference is authorized merely by this implementation commission.

## 10. Investigation budget

Prepare a complete investigation cost reservation covering:

- Synthetic route qualification.
- Real candidate generation.
- Independent editorial evaluation.
- Any permitted corrective invocation.
- Failure and recovery expenditure.

Keep the proposed reservation below $5.00.

Use actual Worker accounting conventions.

Distinguish subscription allowance-equivalent cost, estimated provider cost and observed billed cost.

Unknown quota or billing exposure must remain explicit.

Do not dispatch if the required reservation or authorization is missing.

## 11. Demonstrate behavioural project understanding

Prepare deterministic fixtures proving that project intent affects a meaningful decision.

At minimum, demonstrate that:

- A candidate inconsistent with the book's learning objectives is rejected or excluded.
- Stale or unconfirmed intent cannot authorize execution.
- The selected finding is linked to an educational objective.
- The evaluation rubric is derived from the approved work objective.
- Candidate scope cannot silently expand.

Distinguish these deterministic demonstrations from evidence that a model actually used the supplied purpose.

The latter will be established during operational qualification.

## 12. Focused integration tests

Demonstrate the complete candidate lifecycle with deterministic test substitutes:

- Source and finding resolution.
- Purpose resolution.
- Work Envelope registration.
- Scoped Worker request.
- Structured candidate response.
- Durable candidate retention.
- Writer validation.
- Workbench handoff.
- Evidence correlation.
- Retained learning retrieval.

Include failure cases for stale context, unavailable routes, unauthorized scope, duplicate submission, unknown execution outcome and lost transient output.

A mocked end-to-end fixture qualifies contract integration only.

Do not report it as a live intelligent-team workflow.

Keep focused regressions small.

Do not classify an important regression as long solely to remove it from routine verification. Investigate test runtime and preserve an appropriate fast contract-checking path.

## 13. Independent review

Commission the outstanding focused independent source-level review.

The reviewer must inspect the actual Mission, Worker, Writer and Workbench integration boundaries.

Specifically assess:

- Authorization.
- Project identity.
- Data disclosure scope.
- Candidate-only effects.
- Durable result ownership.
- Model route governance.
- Cost reservation.
- Unknown-result recovery.
- Evidence integrity.
- Canonical manuscript protection.

Permit focused deterministic test execution.

Resolve concrete critical or major findings.

Record optional enhancements separately.

If no independent reviewer is available, retain the gate as pending.

## 14. Operational preflight package

At completion, produce a concise approval package containing:

1. Recommended chapter and finding.
2. Proposed or confirmed book-purpose contract.
3. Exact frozen source and report identities.
4. Candidate request and permitted effects.
5. Proposed Worker route.
6. Synthetic route probe plan and cost.
7. Data policy and disclosure boundaries.
8. Candidate-isolation evidence.
9. Durable artifact mechanism.
10. Independent review verdict.
11. Proposed investigation cost reservation.
12. Required service operations.
13. Expected evaluation and evidence.
14. Failure and recovery procedure.

Distinguish completed engineering from actions awaiting operational authorization.

## 15. Book learning record

Record what this stage teaches us about harness engineering.

In particular:

- Purpose as operational context.
- Authorization versus execution.
- Transient execution state versus durable knowledge.
- Model access versus application-owned effects.
- Capability contracts.
- Ambiguous outcomes and recovery.
- The distinction between integration tests and live intelligent cooperation.

Map these discoveries to relevant manuscript chapters.

Do not automatically edit the manuscript.

## 16. Deliverables

Produce:

- HARNESS-02A-R1 completion report.
- Minimal implementation changes.
- Candidate book-purpose contract.
- Three editorial cultivation candidates.
- Focused integration and regression evidence.
- Durable candidate demonstration.
- Independent review.
- Worker qualification plan.
- Operational approval package.
- Updated programme status.

## 17. Restrictions

- No manuscript disclosure without explicit approval.
- No model inference without explicit approval.
- No unapproved production service restart.
- No canonical manuscript changes.
- No generic H6 authorization weakening.
- No new execution ledger.
- No unrelated architectural expansion.
- No unauthorized fallback.
- No commit or push.
- Preserve concurrent repository changes.

## Completion criterion

HARNESS-02A-R1 should close the implementation gaps necessary for the first real cultivation workflow.

Once the implementation, deterministic qualification and independent review are complete, stop at the operational approval boundary.

Do not start HARNESS-03.

The next execution stage must demonstrate a genuine working team cultivating a real book chapter.
