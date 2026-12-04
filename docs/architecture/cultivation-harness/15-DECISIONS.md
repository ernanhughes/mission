# 15 — Decisions and unresolved questions

This is a proposed decision register. None of these entries is owner acceptance.

| ID | Topic | Current position | Status / next evidence |
|---|---|---|---|
| D-01 | Is harness a new app/service? | Prefer federated logical architecture and existing services. | PROPOSED; challenge duplication in review. |
| D-02 | Pi vs Worker | Pi as agent engine; Worker as governed execution gateway; Mission as orchestration/authorization. | CONDITIONALLY QUALIFIED for HARNESS-02 design; validate Worker chapter-context route before launch. |
| D-03 | Domain-state ownership | Keep domain state with Writer, Work, Check, ALIVE, etc.; Mission references it. | Strong current evidence; confirm cross-app exceptions. |
| D-04 | Common event bus | No new broker justified. ALIVE pub/sub alone is not durable delivery. | Defer until a concrete replay/throughput use case. |
| D-05 | Project understanding | Build evidence-grounded profile from versioned claims/pointers. | Implemented as a read-only Mission projection for Mission/Worker/book. Confirmed charters alone express owner intent; book profile enforces candidate-only and HARNESS-02B live gate. Freshness/learning across workflows remain unqualified. |
| D-06 | Team semantics | Shared objective + differentiated roles + traceable handoffs/evaluation. | Candidate contract in 18; no blanket access or implied authority. |
| D-07 | First slice | One Harness-book chapter finding → bounded Worker proposal → Writer evidence → independent assessment → Workbench author decision → Mission trace. | Preferred candidate; deterministic Writer baseline frozen as `edit-20261204T005824203220Z-2fddb251c810`. Exact chapter/finding awaits author selection; Worker route, isolation and cost reservation are still gated. See 19 and 24. |
| D-08 | Model governance | Worker only; $5 hard app-side investigation cap; estimate/reservation before inference. | Binding project instruction; billing cap is not provider-enforced. |
| D-09 | Learning evidence | Retrieval does not establish improvement. | Compare on frozen task family; retain negative results. |
| D-10 | External code | No third-party code import in this stage. | Binding; later license review and version pin required. |
| D-11 | Persistent commissions and handoffs | Keep complete commission text, provenance, authority, execution status and next handoff in the architecture package. | Owner-directed corrective action; current R1/purpose source is still missing, so implementation is paused. See `COMMISSION-REGISTER.md`, `CURRENT-HANDOFF.md` and `29-MISSING-DOCUMENTS.md`. |
| D-12 | Authoritative book purpose | Do not promote the Mission project description, chapter-purpose metadata or agent synthesis into book-level owner intent. | Proposed book-purpose contract is referenced but unavailable; preserve unknown status until supplied and approved. See 27. |

## Unresolved questions for HARNESS-02

1. Can an existing Worker backend accept bounded chapter context, return an isolated candidate artifact, and enforce path scope without changing the canonical book?
2. Which Mission objective/envelope records should own the new task, or is a minimum additive field needed?
3. Can Writer evaluate a candidate snapshot without writing to the canonical source or registering an unreviewed path?
4. Which exact chapter/finding and evaluation rubric will the owner select?
5. Which independent reviewer is available, and how will condition/model leakage be reduced?
6. Is the current Worker route suitable under the book data policy, and can total cost be reserved under $5?
7. Which evidence should survive a Worker restart, and what idempotent reconciliation path exists for an ambiguous result?
8. Does a profile manifest add operational value beyond the existing Project Intelligence and owner reports for this slice?
