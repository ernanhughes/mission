# AR-03-R1 — Candidate and critique contract

Each operation is tied to the selected ALIVE project/chapter, capture, full source digest, selected-text digest, and body-relative span. Candidate generation is Worker-backed and returns three alternatives in the live demonstration. Candidate validation rejects malformed output and checks ordered protected tokens, including code, links, URLs, Hugo shortcodes, equations, numbers, quoted strings, and citation-like tokens. This is a bounded token-preservation guard, not a proof of semantic equivalence or an exhaustive policy parser.

Critique is a distinct Worker operation and carries the digest of the candidate revision it assessed. Editing the revision clears stale critique; operation inputs are locked while busy. Exact source SHA is recalculated and compared with reported/requested identity. Historical source selection remains distinct from current content.

The contract does not authorize applying a candidate to a manuscript. See `AR-04-HANDOFF.md` for future authority requirements.
