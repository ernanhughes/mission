# Harness Engineering From First Principles — R1 feedback packet

**State:** Research handoff only; no manuscript edits.  
**Updated:** 2026-12-04.  
**Corpus boundary:** Registered original 30-chapter corpus remains authoritative. Unregistered `edition-2/` drafts are preserved and are not selected or promoted.

## Evidence-based lessons

| Engineering observation | General lesson | Suggested destination |
|---|---|---|
| A confirmed purpose and active Work Envelope constrain task context, but do not alone authorize model execution. The lifecycle also requires a separately approved exact-scope Work Outcome proposal. | **Context and authority are different records.** A relevant goal does not grant an effect. | Ch. 4 (state and projections), Ch. 12 (authority boundaries), Ch. 14 (execution gates) |
| An invocation-local retry flag disappeared with coordinator state. Mission now records a deterministic claim in existing Work Outcome `WoExecutionLink` before dispatch. | **Execution identity must survive process interruption.** Stable submission identity and an atomic claim prevent duplicate work. | Ch. 4 (records/projections), Ch. 8 (evidence identity), Ch. 17 (durable state) |
| Mission's fixed line span and Workbench's editable paragraph blocks are distinct representations of a passage. | **Applications need semantic contract compatibility.** Matching bytes in one representation does not prove a usable span in another. | Ch. 6 (contracts), Ch. 8 (source identity), Ch. 24 (application coordination) |
| A Writer receipt can be fresh and valid while referring to another replacement. Mission now checks exact candidate, source, span, transformation and Worker provenance fields. | **Evidence must bind to its subject.** A valid receipt ID is not proof that it describes the requested candidate. | Ch. 8 (provenance), Ch. 12 (trust boundaries), Ch. 14 (gates) |
| The Worker default policy lists fallbacks, while explicit model selection narrows one invocation. A dedicated one-route private generator policy is now configured. | **Policy declarations need execution enforcement.** Metadata is not a guard unless the runtime applies it. | Ch. 14 (execution gates), Ch. 17 (budget) |
| The digest-only execution summary could not restore a private result after restart. R1 now has a separate, opt-in Worker result cache bounded by identity, size, count, total capacity and TTL; keyed loopback retrieval recovered a synthetic result and usage evidence after a fresh service instance. | **Preventing replay and recovering useful output are separate capabilities.** Keep private result artifacts short-lived and scoped to the authorized operation. | Ch. 4 (durability), Ch. 8 (evidence), Ch. 17 (recovery) |
| Request construction previously followed the durable Mission claim. Moving deterministic construction and authorization/source revalidation before claim removed a synthetic prompt-limit failure without consuming the reservation. | **Preparation is a state boundary.** Validate deterministic inputs before making an irreversible dispatch claim. | Ch. 4 (state transitions), Ch. 14 (execution gates), Ch. 17 (budget) |
| Workbench now keeps a completed assessment reference only when it binds to the exact candidate digest, names a distinct evaluator family and retains a result digest and verdict. | **Evaluation evidence is about a specific subject.** It remains separate from author approval. | Ch. 8 (provenance), Ch. 12 (authority), Ch. 15–18 (evaluation) |
| The reservation is an application-side bound; Worker allowance estimates, actual provider billing and unknown invoice state are distinct. | **Cost governance must preserve provenance and uncertainty.** Never turn unknown billed cost into zero. | Ch. 17 (budget and ledger), Ch. 8 (evidence) |
| Workbench pending admission is not Writer validation, independent semantic evaluation or author acceptance. It now stores `independent_evaluation: not_run`. | **Execution, validation, evaluation and acceptance are separate gates.** Structural PASS does not establish intellectual quality. | Ch. 12 (authority), Ch. 15–18 (evaluation), Ch. 24 (coordination) |
| The programme learning record was available for retrieval; a new synthetic contract outcome is now recorded and retrievable by project/objective. It is not a real editorial outcome. | **Knowledge access precedes accumulated experience.** An available note is not proof the workflow learns; outcome provenance and retrieval must be demonstrated. | Ch. 4 (records/projections), Ch. 8 (provenance), Ch. 19–24 (experience/coordination) |
| The Workbench service route accepts a local caller header and loopback request but does not cryptographically authenticate another process. | **Trust boundaries must be stated honestly.** Pending-only behavior can limit consequences without upgrading caller identity. | Ch. 12 (trust boundaries), Ch. 14 (gates) |

## Qualification boundary

The focused Mission, Worker and isolated Workbench synthetic checks show that deterministic contracts can be composed and that a retained Worker result can continue through the existing downstream owners without replay. They do not prove model adherence, editorial improvement, live service cooperation, author selection, or operational reliability. Per-candidate evaluator dispatch and authorization, production authorization provisioning, live operational qualification and independent final review remain open. No lesson should be presented in the book as a successfully demonstrated live cultivation outcome.

## Preservation instruction

This packet is for the book-development agent's research queue. Do not copy it into a chapter verbatim, rewrite the registered corpus, or use it to select edition-2 drafts. Promote a lesson only after its evidence status and independent acceptance are explicit.
