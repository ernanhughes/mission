# AR-04A-R3 — Final safety qualification

**Decision: CONDITIONAL / NOT ACCEPTED for AR-04B application.** AR-04A-R2's integrated pending-proposal workflow remains accepted as a demonstrated capability. This qualification closes source digest revalidation and the late-critique UI race, but cannot certify operator authority, approval consumption, Writer-to-Workbench validation, all material reliability cases, or independent engineering acceptance. Keep application disabled and AR-04B on HOLD until blockers are closed.

## Gate matrix

| Gate | Decision | Evidence / remaining condition |
|---|---|---|
| A. Existing live proposal workflow | Accept as previously demonstrated | Retained proposal `rs-90220e2783264259`; exact identities and provenance are in AR-04A-R2 records. No new generation was made. |
| B. Proposal restart durability | Conditional pass | File-backed persisted state digest was identical before/after an observed process gap; proposal remained pending. This was not a controlled graceful restart because the stop was rejected by the process manager. |
| C. Immutability and idempotency | Pass for tested cases | Identical retry returned the proposal; conflicting key reuse and stale ALIVE source digest were rejected. Existing tests keep accept/edit blocked. No application was attempted. |
| D. Isolated operator authority | **Open / blocker** | Pairing proves possession of a local session, not a verified human principal. No scoped isolated operator identity was demonstrated. |
| E. Exact approval binding | **Contract specified; not implemented/qualified** | Requirements are documented in `AR-04A-R3-OPERATOR-AND-APPROVAL.md`. There is no production approval receipt or consumer. |
| F. Writer validation semantics | Partial | Actual outcome remains `passed_with_semantic_unknown`; deterministic checks and unknown finding evaluation are separated in the validation contract. |
| G. Writer-to-Workbench validation contract | **Open / blocker** | Mission stores the Writer result, but Workbench does not independently verify it against proposal, current source, replacement, policy and freshness. |
| H. Async response isolation | Partial pass | Late generation after passage switch and late critique after candidate switch are tested. Out-of-order competing generation, capture/chapter changes and complete malformed-envelope/provenance matrix remain open. |
| I. Protected-content enforcement | Partial | Existing source and candidate identity checks plus prior focused tests are retained. The complete protected-token matrix is not evidenced by this R3 run. |
| J. Draft and navigation reliability | Partial | Browser storage failure is surfaced, and session restoration has test coverage. Unsaved-navigation warning and all corrupt/restored provenance variants remain unqualified. |
| K. Export compatibility | Partial | Exact frontend Blob bytes and the download link boundary are tested. This is not an observed browser download. No compatible Writer parser/preview accepted this Markdown export; repeated-text matching remains ambiguous. |
| L. Independent engineering review | **Not performed / blocker** | Worker `/health` on `127.0.0.1:7317` refused the connection. Supported Worker-only process launch was rejected by execution policy. No provider or local model fallback was used. |
| M. Source mutation protection | Pass for this qualification | No source apply operation ran. Before/after hashes remain equal; proposal remains pending. |
| N. Durable evidence | Partial | R2 runtime and R3 JSON checks are retained. No R3 screenshot or actual browser download file exists; equivalent exact-byte test evidence is retained for export. |

## Retained proposal identity

- Proposal `rs-90220e2783264259`; conversation `20261202-012526-55f6`; paragraph P3.
- Isolated project `ar04a-r2-isolated-distillation`; capture `e01ee754-4efb-491b-b87f-24cd5abb15e6`.
- Source SHA-256 `0652cd1f1fbf3eda0108b4720c96c43e5b5699a179bfeaa42c29c7e98eb0f539`.
- Selected paragraph SHA-256 `2297f94f381f5abcba0b8ae16d5c3cfd15f0d84815e66bd0a4e42bd9363de063`.
- Replacement SHA-256 `264928ff38f9d5fbc1140662b0034a1806931146dd1c28c8c038e079b6847a54`.
- Idempotency key `77ca8c01-14f7-47e9-87a4-655e05c305a6`.
- Generation / critique Worker requests `wrq_bceceda5d23f4dfe7cdb53d2a0e948a9` / `wrq_13ce767b332d5c212e76129d971b4071`.

These are references to the retained authoritative record and R2 evidence, not a claim that R3 recreated the original runtime session.

## Focused verification

- Mission frontend: `npm test -- src/test/EditorialWorkbench.test.tsx src/test/ReviewStudioPage.test.tsx` — **16 passed**, 3.48 s. Both files are marked `@vitest-long`; this run was directly relevant to the acceptance gate.
- Mission backend `backend/tests/test_editorial_ai.py` — **8 passed**, 10.67 s (prior focused R3 run).
- Workbench `tests/test_review_studio_candidate_admission.py tests/test_proposals_checks.py` — **17 passed**, 11.07 s (prior focused R3 run; includes stale current-source ALIVE digest rejection).
- No broad suites or long Writer capability-resolution corpus were run. The latter remains intentionally deferred.
- No Writer parser was run because the retained Writer `quality verify` JSON interface does not establish a parser for this Markdown export.

## Cost and data boundary

No R3 inference ran. R2 generation/critique estimate was `$0.0006984`; prior recorded conservative estimate was `$0.0199051`. Because the records may overlap, the traceable pre-R3 subtotal is between `$0.0199051` and `$0.0206035`; the UI `$0.0084` is not added because its coverage may overlap. Actual provider invoices and quota remain unknown. The `$5.00` per-investigation ceiling was not approached. No manuscript passage was sent for this R3 engineering review; no review request was submitted.

## Decision

AR-04A is **not accepted as a gate to isolated application**. Close D, E, G, and L, then complete open material H–K checks and source-mutation review with independent Worker review. AR-04B remains HOLD. AR-04C remains HOLD. Do not approve, apply, or publish the retained proposal as part of this qualification.
