# AR-03-R1 — Implementation record (current)

Status: implemented with AR-03-R2 corrective changes. Repository baseline: `90295020a30dfa886229c03b03486b4d0e1cc9a7`; changes remain uncommitted. Preserve unrelated working-tree modifications.

Review Studio now provides source-aware passage selection, Worker-backed candidate generation and critique, manual refinement, session-scoped draft persistence, and Writer-compatible suggestion export. The backend validates source markdown against its digest, limits and validates candidate payloads, and handles malformed Worker envelopes as errors. The UI binds critique to a candidate digest, locks mutable inputs during operations, displays source identity, and exports provenance. Full implementation paths are listed in `AR-03-R2-CLOSURE.md`.

Canonical manuscript writes remain unavailable. Draft storage is browser-session storage, not durable governed proposal storage. This is a read-only editorial workflow and is not an AR-04 apply implementation.
