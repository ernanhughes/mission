# AR-01 source contracts

## Writer discovery/read model

- MC route: `GET /api/writer/books` (`backend/mission_control/api/writer.py::list_writer_books`).
- Source: Mission Control's current Writer `writer_editing_book` adapter resources (`WriterService.workspace`). This is report evidence, not canonical content.
- Useful fields: `project_id`, report ID, `source_revision`, `chapters[]`, chapter `source_fingerprint`, `chapter_id`, `relative_path`, `status/current`, finding IDs/codes/severity, locators, excerpts, reasons, recommendations and limitations.
- Freshness of Writer records is preserved from the existing adapter. Empty/unavailable/malformed workspace states are not filled with fixtures.

## ALIVE-backed content

- Status/inventory: `GET /api/living-book/projects/{project_id}`.
- Content: `GET /api/living-book/projects/{project_id}/chapters/{chapter_id}`.
- Response contract used: `LivingBookStatus.book.chapters[].chapter_id`; `LivingBookChapterContent.chapter_id`, `path`, `title`, `sha256`, `word_count`, `markdown`, sections, figures and status. Before rendering, runtime validation requires a matching chapter ID, string Markdown, a 64-hex SHA-256 and numeric word count; malformed HTTP-200 bodies are surfaced as read errors.
- MC's API maps a registered project to an ALIVE book and reads through its approved source. The UI does not call ALIVE directly.

## Identity and association

The Writer locator identifies a file path; the Studio extracts the final filename and requires exactly one identical `chapter_id` in the ALIVE inventory before reading it. No approximate title match or rendered character offset is used. If identity is absent/duplicate, the source is not opened. A selected passage is transient browser selection only.

Writer association state is `Matched` only when the report chapter `source_fingerprint` exactly equals the live ALIVE content `sha256`. A mismatch is `Unmatched revisions`; unavailable or unverified content is `Unresolved`. Findings remain visibly labelled as unanchored report evidence when hashes differ. This is intentionally conservative; Writer and ALIVE may use different fingerprint normalization, in which case findings remain unresolved until a shared revision contract is established.

## Read-only boundary and failure behavior

Only GET APIs are called. No source write, annotation API, model action, Workbench endpoint, Improve CLI, Fabric activation, or new local persistence is used. Error, unavailable service, malformed inventory, chapter mismatch, duplicate identity and loading states render explicitly. The exact branch/hash is shown through the content SHA; upstream Git revision is not inferred from this hash.

Live availability of either service was **not verified** during this stage. At AR-01 runtime check, `127.0.0.1:8790` and `127.0.0.1:5173` refused connections.

Repository SHAs, branches and baseline dirty paths are recorded in `AR-01-IMPLEMENTATION.md`. Inspect's repository discovery index was refreshed deterministically. Its semantic capability reports were not rerun because the configured inspection route is an inference call and paid inference is prohibited in this stage.
