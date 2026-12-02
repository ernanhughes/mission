# AR-01L artifact identity investigation

## Result

**Hash semantics are compatible for exact source bytes. Current Writer evidence is stale against the present book tree.** A common cross-application artifact identity contract was not found in the inspected read interfaces. No new contract or implementation was introduced.

## Implementations inspected

| Owner / path | Hash input and behavior | Identity and revision limits |
|---|---|---|
| Writer Editing, `C:\Projects\writer\packages\writer-runtime\writer_runtime\domains\editing\engine.py` | Reads `path.read_bytes()` and applies SHA-256 to those exact bytes. `source_fingerprint` is lowercase hex. No newline, Unicode, whitespace, Markdown or front-matter normalization is applied before the fingerprint. | Report carries project/chapter IDs, relative path, source revision and dirty state. This is a file-content fingerprint, not itself the Git commit. |
| ALIVE Living Book, `C:\Projects\alive\alive\sources\project.py` and `alive\living_book\service.py` | Source manifest stores SHA-256 of exact file bytes; `read_text` re-reads bytes and verifies the manifest digest before UTF-8 decoding. Living Book chapter payload returns that file digest. Rendered `markdown` is derived from the body and omits front matter, but the chapter digest covers the entire file. | Chapter API provides project ID, path-based chapter ID, path and content hash. The response inspected does not provide a Git commit identity. A hash proves exact bytes, not repository revision provenance. |
| Workbench chapter-improve, `C:\Projects\workbench\src\workbench\chapter_improve\stages.py` | `select_run` hashes `path.read_bytes()` and decodes UTF-8 for prose analysis. The hash is byte-exact. Workbench also has distinct text-level revision hints in `service.py` that explicitly read CRLF as LF; those hints are not interchangeable with its source-file hash. | Path/root and chapter name are used by the local service. It is not a shared artifact identifier with Writer or ALIVE. |
| Improve corpus, `C:\Projects\improve\src\improve\corpus\ingest\hugo_reader.py` | `exact_hash(raw)` is a byte-exact source-file hash. `corpus\domain\hashing.py::text_hash` is a separate NFC + newline + whitespace + case normalized cache/change hash and must not be used as proof of exact bytes. | Hugo document identity is derived separately from site/path. The indexed source hash belongs to the underlying file version. |
| Improve apply, `C:\Projects\improve\src\improve\apply\writer.py` | Before/after SHA-256 is over raw bytes. The UTF-8 decoder separately preserves a BOM and newline style for round-trip writes. | Apply receipts bind file path and before/after hashes; these are not an application-wide artifact ID. |

## Real persisted Writer report comparison

Mission Control's PostgreSQL read model was queried in a read-only transaction. It contains Distillation report `edit-20261127T204534922742Z-43659031edd8`, last checked `2026-11-27T20:45:34.895655Z`, with `source_revision=f46bc8aae958c7892d5db3c70bead10e3f5ceb6c`, `source_dirty=true`, and 42 chapter records. The book repository currently is clean at `826130c8b4ae9d5c083322dacbf4b9f66bd970af`.

Each of the 42 stored Writer chapter fingerprints exactly matched SHA-256 of the corresponding Git blob at the report's recorded source revision (`git show <source_revision>:<relative_path>`): **42/42**. None matched the corresponding current on-disk chapter bytes: **0/42**. All 42 report chapter `current` flags are false. This establishes that the report is correctly byte-bound to its recorded snapshot and now stale against the current tree. It does not establish a live ALIVE/API/UI match.

For the actual current `06-chapter.md`, raw size was 26,931 bytes, 593 LF and 0 CRLF, no UTF-8 BOM. Its raw SHA-256 was `0652cd1f1fbf3eda0108b4720c96c43e5b5699a179bfeaa42c29c7e98eb0f539`; the persisted Writer report fingerprint was `be204b098254b83b622e6e01849b2eb0c97e8f92955facdcd522b6034c8d8314`. Converting the same in-memory bytes from LF to CRLF changed the digest (`8f09f8597191126e295b0cc640441bff034e88835a1d7841fb4fb2d550dd42be`). No source file was rewritten. Thus line endings are part of exact byte identity.

## Identity dimensions and gaps

- **Artifact owner:** Writer owns the report; ALIVE owns the registered source snapshot/content. Mission Control is a read-only composition layer.
- **Artifact ID:** Writer uses IDs such as `chapter:distillation:06-chapter` and a relative path. ALIVE uses project ID plus filename chapter ID such as `06-chapter.md` and a source path. Review Studio's path-basename mapping is an adapter correspondence, not a shared canonical ID. It fails closed for zero or multiple inventory matches.
- **Content hash:** Writer Editing and ALIVE Living Book are both SHA-256 over exact raw bytes. No byte normalization is applied. UTF-8 encoding, BOM, front matter and line endings are included exactly as stored. The ALIVE renderer's returned body text is not the hash input.
- **Revision:** Writer records a Git source revision, which is now displayed as **Writer source revision** in Review Studio. ALIVE's inspected chapter response reports the content hash and path, and the book view includes a capture reference, but not a Git commit. Identical byte hashes can establish identical file content, not the repository lineage that supplied it. Do not label the Writer Git revision as ALIVE's revision.
- **Paragraph identity / spans:** The read contracts inspected here do not establish one shared, stable paragraph ID and exact source span across all owners. That remains an AR-02 investigation, not an AR-01L conclusion.
- **Selection hash:** No cross-owner selection identity contract was established.

## Conclusion and recommendation

Retain separate, explicitly named identities (`source_revision`, `raw_file_sha256`, and any logical-text/rendered hashes). Do not label a normalized text hash as exact source identity. The existing byte hashes can be correlated for the same project/path and exact bytes; the present Writer report demonstrates the expected stale behavior. Before claiming a globally shared artifact ID or source revision, inspect ALIVE's deployed registration/runtime and paragraph/source-span contracts. Reuse its manifest and Workbench source mapping where they fit; do not introduce a second parser or apply engine.

Live compatibility remains unverified because ALIVE and Mission Control were not running. Independent follow-up review returned CONDITIONAL GO for the correction and confirmed the AR-01L BLOCKED gate. The implementation therefore remains strict: fingerprint equality links evidence only for equal live source bytes; stale/unresolved evidence stays unanchored.
