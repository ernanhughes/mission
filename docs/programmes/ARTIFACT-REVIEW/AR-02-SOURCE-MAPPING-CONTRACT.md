# AR-02 source mapping contract

## Selection record

The selected paragraph is an immutable reference into the exact ALIVE chapter response that was rendered:

```json
{
  "schema": "mission-control.source-selection.v1",
  "document_id": "<project_id>/<alive_chapter_id>",
  "source_path": "<ALIVE chapter path>",
  "source_revision": "<ALIVE capture_ref, or content SHA-256 if no capture ref exists>",
  "source_sha256": "<ALIVE exact-source SHA-256>",
  "source_span": {
    "unit": "unicode_codepoint",
    "start": 0,
    "end": 556
  },
  "source_text": "<exact source substring at [start, end)>"
}
```

The example offsets describe the live Distillation 06 selection and are evidence, not a fixture. The UI displays the path, offsets, span length, ALIVE revision/capture and digest with the exact source text.

## Invariants

1. The source document is the Markdown string returned by ALIVE for the selected project/chapter; no DOM text, line-height, pixel or rendered-text offsets are used.
2. The ALIVE chapter SHA-256 is the source identity supplied by the owning API and covers the source file bytes. The JSON Markdown response is the decoded source body. The selection binds to both the capture reference (when supplied) and that digest.
3. Offsets are half-open Unicode code-point offsets into the original ALIVE Markdown string. CRLF is normalized only for block parsing; a boundary map converts back to the exact original string. `source_text` is sliced from that original string and is validated by deterministic tests.
4. A paragraph is selectable only when the existing BookMarkdown block parser recognizes a supported prose paragraph, the original-source span is nonempty, and a valid 64-hex source digest is present. Pointer and keyboard actions select the whole paragraph.
5. Distinct repeated passages have distinct `[start, end)` spans. The source revision and offsets, not textual uniqueness, disambiguate them.
6. Headings, lists, quotes, code, figures, tables and rules have no paragraph selection. Known unsupported fallback forms (indented code, setext/higher headings, raw HTML, reference definitions, shortcode/directive syntax, malformed tables) also receive no source span.
7. Writer evidence is chapter-matched only when its `source_fingerprint` exactly equals the ALIVE chapter SHA. A mismatch is stale/unmatched; unknown or unavailable source is unresolved. A pinned ALIVE source is always labeled as a capture match and accompanied by the historical-version warning.
8. A selection is display-only and is cleared when the selected artifact changes. It creates no authority to mutate and cannot be passed to an apply endpoint.
9. Any future consumer must re-read the owner source and require the same document ID, revision and SHA before using the span. A changed digest, ambiguous chapter match, or span whose exact slice differs is stale and must be rejected.

## Scope and known limits

The initial supported target is a complete prose paragraph produced by the existing renderer's parser. The mapper intentionally does not promise source spans for all Markdown/shortcode constructs. Newly encountered syntax defaults to nonselectable when it matches the unsupported block checks; additions to the parser must add a source-span adversarial test before enabling selection.

ALIVE supplies exact chapter content and a SHA but no paragraph span list. Workbench exposes a stronger mapping contract for its own live document: its Reader projection is accepted only when the full normalized document revision matches, complete source text matches the span, and exactly one local editable paragraph owns it. Its offsets are newline-normalized, and mixed-line-ending files are not editable. Workbench's active local document may differ from ALIVE's pinned historical capture, so those offsets cannot be joined to this ALIVE document without an exact whole-document identity match. The UI instead extends the existing shared BookMarkdown parser over the ALIVE source itself, using Workbench's `unicode_codepoint` and exact-slice invariant. This is safe for read-only inspection; it is not an edit authority.
