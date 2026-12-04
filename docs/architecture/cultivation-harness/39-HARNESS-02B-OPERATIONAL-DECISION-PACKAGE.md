# HARNESS-02B — Operational decision package

**State:** Prepared for future owner review; not an approval or execution request.  
**Updated:** 2026-12-04.  
**Authority:** HARNESS-02A-R1 engineering only. The approval record in [28](28-HARNESS-02B-APPROVAL.md) remains **NOT APPROVED**.

**Planning update:** Document [47](47-HARNESS-02A-R1-FINAL-ENGINEERING-CLOSURE-REPORT.md) reconciles this proposal under commission 46. The four editorial calls remain one generation plus three independent evaluations. Two live Worker route-admission probes with synthetic, passage-free inputs are separately proposed, one per route. All six calls and their dated allowance-equivalent estimates are listed below. No call, disclosure, approval or reservation is currently authorized or provisioned.

## Proposed first investigation

**Recommendation:** Candidate 2, Chapter 17, “A ledger refusing the fifth request.” It tests durable budget state and recovery, matching the programme's current engineering objective. The shortlist is in [32](32-HARNESS-02A-R1-CANDIDATES.md); its recommendation is not an owner selection.

| Binding | Proposed value |
|---|---|
| Project / purpose | Harness Engineering From First Principles / confirmed purpose revision `1.0.0` |
| Writer report | `edit-20261204T005824203220Z-2fddb251c810` |
| Writer report fingerprint | `2fddb251c810768e32830a9bdd98bae0ee80c8e34f8545b0f761ca76753b0138` |
| Finding | `edfinding:946d2a3c2a26dc70` (`READABILITY.LONG_SENTENCE`, a human review signal, not a proven defect) |
| Chapter / source | `chapter:harness:17-chapter`, `content/books/harness/17-chapter.md`, frozen source SHA-256 `ca7fcd29f162acb7761aca8a54fe255f5b816b036d15e3d1fd99b5a2af8b591e`, lines 387–400 |
| Educational objective | Explain durable spend decisions versus event history, replay, idempotency, corruption and terminal-state recovery |
| Proposed effect | Three isolated pending candidate artifacts; no canonical manuscript write |

The exact owner-visible passage is retained in document 32. No passage was sent to a model. Before any disclosure, the owner must select one shortlist candidate and confirm the exact current source bytes and report/finding references.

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

The two route-admission probes would be live Worker/provider calls with synthetic, passage-free input; they are proposed, not run or authorized. They are distinct from the four editorial calls and are not “synthetic model execution.” Current route availability and catalogue pricing remain unknown; refresh both Worker preflights and estimates before any operational request. The Luna probe estimate deliberately uses the full dated per-evaluation estimate as a conservative cap, not a recalculation from current pricing. Estimates come from the recorded 2026-11-08 catalogue schedule and are allowance-equivalent, not provider invoices or an enforced billing cap.

The proposed **$2.00** application-side reservation covers the four editorial calls (`$0.50` per call). The two separate route probes have a combined dated estimate of **`$0.0008736`**; if approved, include an additional bounded reservation for them in the same **$5.00 maximum investigation commitment**. The previously proposed `$0.50` per probe would make the six-call application-side commitment **$3.00**, leaving `$2.00` unreserved. A correction call is excluded and requires a new bounded owner decision. No reservation is currently created or authorized.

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

## Decisions required from the programme owner before HARNESS-02B

1. Select Candidate 1, Candidate 2, Candidate 3, or none; confirm the exact source revision and bounded passage.
2. Explicitly approve or decline disclosing that exact selected passage to Worker under the private route/data policy above.
3. Approve or change the `$2.00` application-side investigation reservation; it must remain within the existing `$5.00` hard ceiling. This is not a provider invoice or guarantee.
4. Approve the proposed generation and independent-evaluation routes after the remaining route, evaluator-contract, cross-application and recovery gates are accepted.
5. Confirm the normal Workbench pairing/author-review operational path when it is available; no pairing bypass is proposed.

This document records proposed values and unfinished gates. It does not set the approval record to approved, create a proposal, reserve funds, dispatch Worker, disclose a passage, write to Writer/Workbench, restart a service, or authorize HARNESS-02B.
