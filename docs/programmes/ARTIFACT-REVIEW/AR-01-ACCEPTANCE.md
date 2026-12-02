# AR-01 acceptance

## Verdict: AR-01 implementation accepted conditionally; AR-01L-R1 CONDITIONAL PASS

AR-01's read-only artifact workspace is now demonstrated against the live Mission Control and ALIVE runtimes. AR-01L's original BLOCKED record remains unchanged as historical evidence. Under the revised R1 authority, normal startup completed after preflight; the live page read a real Distillation chapter from an immutable ALIVE pin, displayed its SHA and capture identity, and kept the stale/current-book distinction explicit. A real paragraph was selected and its exact source text/span/revision was shown. See `AR-01L-R1-OPERATIONAL-QUALIFICATION.md` and `AR-01L-R1-LIVE-EVIDENCE.md`.

| Acceptance item | Result |
|---|---|
| Direct Mission Control route and Workspace navigation | Implemented; covered by focused frontend test. |
| Command palette entry | Implemented; covered by focused frontend test. |
| Writer real artifact discovery contract | Implemented via existing `/api/writer/books`; test responses verify UI contract, not live source. |
| ALIVE chapter view through existing renderer | Demonstrated live against Distillation 06; ALIVE returned 4,230 words and the actual chapter Markdown. |
| Source identity / revision | Live Writer fingerprint and ALIVE source SHA both `be204b…8314`; ALIVE mode `pinned`, capture `a632c716-f82b-42a0-85eb-e275caea0e96`, captured 2026-11-19. Writer Git revision remains separately labeled. |
| Writer evidence matching | Exact source bytes match the pinned ALIVE content. This does not claim a match to current manuscript files; Review Studio displays the historical capture warning. Earlier offline identity comparison remains 42/42 report hashes at the recorded Git revision and 0/42 current-tree hashes. |
| Return / deep link | Query-based artifact reference and Writer return context preserve the selected book/chapter; focused tests cover selection and return. |
| Owner unavailable/malformed behavior | Explicit states implemented and covered by tests, including malformed chapter content rejected before rendering. |
| Read-only enforcement | Only GET owner calls; selection is not passed to any mutation operation. No mutation API is exposed. |
| Live source paragraph selection | Demonstrated live: `content/books/distillation/06-chapter.md`, Unicode code point span `[0, 556)`, exact 556-code-point source text, ALIVE capture and SHA shown. No write request was issued. |
| Operational live checks | CONDITIONAL PASS; several navigation/recovery items remain test-only or unexercised. Details and check-by-check evidence are in `AR-01L-R1-LIVE-EVIDENCE.md`. |
| Independent review | AR-01 follow-up review accepted the source revision display conditionally. AR-02 independent review closed the unsupported-block finding after the mapper and adversarial tests were updated; see `AR-02-ACCEPTANCE.md`. |

AR-02 is authorized by the R1 entry condition and is complete at the narrow read-only selection scope. No canonical manuscript mutation, paid inference, Fabric activation, merge or push occurred. Future manuscript edits remain outside this acceptance.
