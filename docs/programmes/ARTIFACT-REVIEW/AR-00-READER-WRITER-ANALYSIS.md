# AR-00 Reader and Writer analysis

## Reader means two different things here

`C:\Projects\reader\README.md` describes local AI narration: versioned narration REST API, persistent jobs, voice registry, audio/subtitle/manifest outputs and a minimal UI. It is a client of manuscripts, not the manuscript reading UI. The repository is in maintenance mode. The actual in-app book reader evidenced in this Mission Control workspace is `frontend/src/pages/LivingBookPage.tsx`, backed by Mission Control and ALIVE. This naming distinction is a critical architecture finding.

## Writer

Writer is a context engineering system with CLI and layered runtime packages. Its Markdown tree includes `writer_runtime/text/markdown/parser.py`, `nodes.py` and `policy.py`; its AI package includes `writer_ai/utils/markdown_parser.py`. It supports structure, paragraphs/spans and policy-aware Markdown handling. The current MC integration is explicitly an evidence/read model: CLI summary/audit/report/show/status/compare, versioned report, locators/fingerprints, freshness and errors. It does not expose a confirmed MC-callable canonical edit API in the inspected contract.

Writer has a broad CLI including workflow graph, `apply` and `finalize` command families, but names are not evidence of applicability to the book-editing journey. Inspect each command/domain implementation and its write authority before reuse. Existing edits-file compatibility is likewise unverified; locate the exact `Current Text` / `Recommended Change` parser and callers before designing import/export.

## Workbench and source mapping

Workbench implements a constrained paragraph-edit loop as described in its README: lossless parsing; stable per-tray IDs (`P3`) and hashes; only plain prose editable; exact proposal target/base; structure/scope checks; protected syntax warnings; explicit accept; one-file commit; undo by revert. This is the best evidenced source mapping + governed write path in the discovered repos. Its own API, service boundary and current cleanliness of target are not established for a Mission Control embedding.

## Safe composition recommendation

- Use MC's living reader for the initial source display and selection only if the underlying source/hash and exact selection can be handed to the authoritative edit service without lossy offset translation.
- Let Writer generate findings and validate editorial constraints; preserve report IDs and fingerprints.
- Let Workbench (or the authority established by deeper audit) own proposal persistence, base-hash checks, approval, source write, commit and undo.
- Mission Control should carry IDs, status and evidence links. It should not copy a canonical chapter into its DB, parse and save edits itself, or synthesize stable IDs that conflict with owner IDs.
- Treat equations, code, citations, measured values, links, shortcodes and protected Markdown structures as read-only unless the owning validator explicitly supports the operation.

## Unanswered contract questions

Read-through: exact MC/ALIVE endpoint, immutable revision identifier, source approval/capture references and how the hash is checked on every read. Selection mapping: rendered DOM position to canonical source offsets, stable IDs, line endings and Markdown extensions. Write-through: callable API/CLI, transaction scope, idempotency key, stale-target refusal, commit identity, recovery and whether MC can obtain the new hash. Existing edit format: exact parser, quoting/escaping and multi-occurrence rules. Preview: same renderer/version as publication. Authentication: local-origin boundary versus cross-service caller identity. These are AR-01 entry blockers for any apply workflow.
