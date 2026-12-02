# AR-00 External research

Research checked 2026-12-01. The source pages are linked inline for follow-up.

## Draftmux

The [Draftmux repository](https://github.com/raine/draftmux) README describes a desktop editor for coding-agent messages/files with live destination previews, handoff from Pi or Claude Code, forked draft sessions, selection-based alternatives and rewrites, manual editing, copy-back, and `show` handoff. Its repository declares MIT (`LICENSE`) and uses Rust/Cargo with platform packaging, Pi RPC and Claude Code integrations. The [product page](https://draftmux.raine.dev/) was not independently fetched by the browser tool; GitHub README is the primary inspected description. The user-supplied [Hacker News item](https://news.ycombinator.com/item?id=50713581) could not be opened, and search did not return that exact item. Discussion-derived alternatives therefore remain unverified rather than guessed.

| Pattern | Adaptation for Mission Control | Reuse / concern |
|---|---|---|
| Context-preserving handoff and return | Keep artifact/source IDs and workflow/session references when opening Studio; return to project/agent view | Stephanie has Writer handoff tests; not shared review state. |
| Inline selection and alternatives | Selection with exact target + base revision; show alternatives as proposals, never apply automatically | Workbench provides bounded proposal checks; Worker is execution boundary. |
| Live target preview | Use the artifact owner's renderer (Hugo BookKit for published book pages) | Avoid duplicate rendering semantics and unsafe HTML execution. |
| Multiple drafts/manual refinement | Draft workspace with immutable original, autosaved proposal and undo | Must remain separate from canonical source and approval record. |
| Forked agent session / critic-only | Worker/Stephanie adapter with explicit task role and provenance; criticize without write tools | Native fork semantics vary by provider; portable context capsule is fallback. |
| Destination formatting / shortcuts | Contextual renderer and keyboard operations inside MC | Useful interaction guidance; Draftmux runtime itself is unnecessary. |

## Reuse assessment

MIT permits adaptation subject to license notice and terms. Direct runtime reuse is not recommended: Draftmux is a single-user desktop editor for short outbound text, whereas this system needs multi-artifact portfolio queues, application-owned authority, project navigation and governed changes. Cargo/Rust packaging, local sockets, native agent CLIs, operating-system updater and per-provider session handling would add a parallel runtime. Adapt interaction patterns; if code reuse becomes attractive, perform a file-level license/dependency/security review and isolate any reused component. The repository's presence of Windows packaging does not by itself establish our support/compatibility criteria.

## Alternatives and limits

The supplied HN item may identify relevant discussion, but retrieval failed. No alternative product was asserted as researched. Search results surfaced `standardagents/dmux`, a worktree/agent multiplexer, which is an adjacent orchestration product rather than a document review equivalent; it is not proposed for reuse. Before AR-02, inspect the actual HN thread/comments and shortlist only alternatives relevant to rich document review, selection mapping, durable approval and multi-format artifact preview.
