# AR-02 handoff

## Gate: satisfied by AR-01L-R1 CONDITIONAL PASS

Live Review Studio used actual Writer and ALIVE data, rendered the pinned chapter, and demonstrated exact paragraph-to-source selection with a visible source span and revision identity. See `AR-01L-R1-OPERATIONAL-QUALIFICATION.md` and `AR-01L-R1-LIVE-EVIDENCE.md`.

## Delivered scope

The initial read-only source-aware workflow extends the existing shared `BookMarkdown` renderer. A supported complete prose paragraph can be selected by pointer or keyboard. The selection displays its exact original Markdown substring, chapter path, Unicode code-point offsets, ALIVE capture reference and SHA-256. Repeated paragraph text is disambiguated by its distinct source span. Unsupported block forms are rendered without source selection. Writer evidence remains linked only when the exact chapter fingerprint matches the ALIVE chapter hash; pinned-source evidence carries a historical-capture warning.

## Retained boundaries

- Mission Control reads Writer and ALIVE through existing GET routes. It creates no alternate source store or annotations.
- Selection is inspect-only. No proposal, approval or apply action is present.
- Workbench remains the candidate future mutation owner; Improve remains responsible for its accepted corpus. No owner mutation endpoint was called.
- The Workbench parser's current-document span API cannot be joined to an ALIVE historical pin without a matching whole-document digest. This slice uses the ALIVE response as the source of truth and the existing shared BookMarkdown parser, matching Workbench's `unicode_codepoint` and exact-slice identity contract.
- Canonical edits, AI inference, paid provider calls, Fabric production activation, merge and push remain out of scope.

## Verification

See `AR-02-ADVERSARIAL-RESULTS.md`, `AR-02-ACCEPTANCE.md` and `AR-02-REUSE-EVIDENCE.md`. Focused short UI/reader tests passed; the build passed. Full suites and marked long suites were not run.
