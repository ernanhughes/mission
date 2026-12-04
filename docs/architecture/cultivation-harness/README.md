# Applied Harness Engineering — discovery, qualification and implementation

**Stage:** HARNESS-02A-R1 context recovery · **Date:** 2026-12-04 · **State:** R1 implementation authorized and in progress; operational execution remains gated
**Scope:** source-grounded discovery, architecture qualification, prior bounded 02A implementation and current HARNESS-02A-R1 implementation. HARNESS-02B remains separately gated.

## Reading order

Read 00 through 16 for discovery/status, then [17 — HARNESS-01 qualification](17-HARNESS-01-QUALIFICATION.md), [18 — Project and team contracts](18-PROJECT-AND-TEAM-CONTRACTS.md), [19 — First slice and baseline](19-FIRST-SLICE-AND-BASELINE.md), [20 — Mission interaction](20-MISSION-INTERACTION.md), [21 — Book learning record](21-BOOK-LEARNING-RECORD.md), [22 — Independent review status](22-INDEPENDENT-REVIEW.md), [23 — HARNESS-02 commission](23-HARNESS-02-COMMISSION.md), [24 — HARNESS-02A implementation report](24-HARNESS-02A-IMPLEMENTATION.md), [25 — 02A review findings](25-HARNESS-02A-REVIEW.md), [26 — 02A-R1 commission record](26-HARNESS-02A-R1-COMMISSION.md), [27 — book-purpose record](27-HARNESS-BOOK-PURPOSE.md), [28 — 02B approval record](28-HARNESS-02B-APPROVAL.md), [29 — missing-document report](29-MISSING-DOCUMENTS.md) and [30 — context-discontinuity learning](30-CONTEXT-DISCONTINUITY-LEARNING.md), [31 — R1 source recovery and authorization](31-HARNESS-02A-R1-SOURCE-RECOVERY.md), [32 — candidate shortlist](32-HARNESS-02A-R1-CANDIDATES.md), [33 — operational preflight](33-HARNESS-02A-R1-OPERATIONAL-PREFLIGHT.md), [34 — REIN and AR-06 engineering inputs](34-REIN-AR06-ENGINEERING-INPUTS.md), and the [recovery manifest](SHA256SUMS.txt). Persistent control records: [commission register](COMMISSION-REGISTER.md), [owner direction](OWNER-DIRECTION.md), [current handoff](CURRENT-HANDOFF.md), [source registry](SOURCE-REGISTRY.md) and [traceability](TRACEABILITY.md).

See [35 — source-bound cultivation preflight](35-HARNESS-02A-R1-SOURCE-PREFLIGHT.md) for the latest deterministic R1 source-verification slice and [36 — Writer candidate handoff](36-HARNESS-02A-R1-WRITER-HANDOFF.md) for the Writer persistence contract and Workbench boundary.

The current supplementary R1 review and final integration commission is [37 — Production boundary and final integration qualification](37-HARNESS-02A-R1-PRODUCTION-BOUNDARY-COMMISSION.md). It was preserved verbatim from the programme owner's supplied assessment and controls the current R1 next actions. It does not authorize HARNESS-02B or live execution.

See [38 — Lifecycle review disposition](38-HARNESS-02A-R1-LIFECYCLE-REVIEW-DISPOSITION.md) for the current finding-by-finding status, focused test results, and independent source review. R1 remains open; 38 does not authorize HARNESS-02B.

The [39 — HARNESS-02B operational decision package](39-HARNESS-02B-OPERATIONAL-DECISION-PACKAGE.md) is a proposal for a later owner decision, not an approval. The [40 — engineering feedback packet](40-HARNESS-ENGINEERING-FEEDBACK-PACKET.md) preserves bounded research lessons without changing the manuscript.

The current focused implementation direction is [41 — Operational Integration Closure](41-HARNESS-02A-R1-OPERATIONAL-INTEGRATION-CLOSURE.md). The real isolated Mission→Writer→Workbench fixture is qualified in [42 — Cross-application Integration Qualification](42-HARNESS-02A-R1-INTEGRATION-QUALIFICATION.md); R1 remains open and all operational restrictions remain in force.

Priority 2's Worker result audit and fail-safe disposition are recorded in [43 — Worker Result Recovery](43-HARNESS-02A-R1-WORKER-RESULT-RECOVERY.md). Ambiguous dispatch is persisted as unresolved without retry; successful response recovery remains open.

The focused continuation instruction from the integration review is preserved verbatim in [44 — Continue Integration Closure](44-HARNESS-02A-R1-CONTINUE-INTEGRATION-CLOSURE.md). It continues R1 with Worker-owned opt-in result recovery, preparation-before-claim ordering, per-alternative synthetic evaluation, verified Workbench assessment provenance, isolated authorization/reservation provisioning and workflow-outcome persistence. No HARNESS-02B or live operation is authorized.

The partial implementation snapshot is recorded historically in [45 — Integration Continuation Implementation](45-HARNESS-02A-R1-INTEGRATION-CONTINUATION-IMPLEMENTATION.md). The consolidated engineering evidence is in [47 — Final Engineering Closure Report](47-HARNESS-02A-R1-FINAL-ENGINEERING-CLOSURE-REPORT.md): evaluator recovery, isolated reservation provisioning, automatic objective-scoped outcomes, the actual Worker HTTP fixture and fail-closed operator view are implemented and synthetically qualified. Independent static review is complete. R1 remains open pending execution of its opt-in concurrent-reservation test against a disposable isolated PostgreSQL `mc_test` database; HARNESS-02B remains unauthorized.

## Evidence labels

- **OBSERVED:** read directly from repository source or configuration at the recorded revision.
- **TESTED / REPORTED:** supported by an existing test or retained report. It was not rerun in HARNESS-00.
- **OWNER-DOCUMENTED:** stated in a project document; not independently established by this read.
- **PROPOSED / HYPOTHESIS:** an architectural direction to validate, not a current capability or accepted decision.
- **UNKNOWN:** insufficient evidence or not inspected dynamically.

HARNESS-02A changed the Mission Harness API/UI and focused tests, added the Harness project to Writer's registry with training disabled, and generated a deterministic Writer baseline. The recovered R1 commission and purpose contract were checksum-verified, then separately approved/confirmed by the owner on 2026-12-04. Engineering may proceed within R1. No model inference, manuscript disclosure, production restart, canonical manuscript modification, commit or push is authorized. Existing source and dirty worktrees remain preserved.
