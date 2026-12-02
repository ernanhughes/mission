# AR-02 implementation

## Status: implemented for initial read-only source-aware selection

Mission Control now supports exact source paragraph selection inside Review Studio using the shared existing `BookMarkdown` renderer.

## Behavior

- Reads the existing Writer workspace and ALIVE project/chapter endpoints only.
- Shows actual Writer findings beside the existing ALIVE renderer; evidence links only when the Writer chapter fingerprint exactly equals the ALIVE chapter SHA-256.
- Labels a pinned-source equality as **Matched to pinned ALIVE capture** and warns that it does not establish a match to today's book files.
- Exposes supported rendered prose paragraphs as pointer- and keyboard-selectable controls.
- Displays the original source path, exact source substring, half-open Unicode code-point offsets, ALIVE capture ref/time and chapter SHA-256.
- Uses distinct offsets for repeated paragraphs. CRLF parsing maps back to the original source string; astral Unicode counts as one code point.
- Leaves unsupported blocks/fallback syntax unselectable. Stale Writer hashes remain unanchored; unavailable/malformed owner data remains explicit.
- No apply controls, proposal records, local notes or source writes were added.

## Implementation boundary

`BookMarkdown` gained an optional source-selection contract. Existing reader call sites do not enable it. Selection metadata is constructed from the same exact Markdown string supplied by ALIVE, not from DOM selection coordinates. This reuses the established renderer rather than adding a second Markdown implementation. See `AR-02-SOURCE-MAPPING-CONTRACT.md` for field and stale rules.

The ALIVE route has source body and SHA but no owner-generated paragraph span list. Workbench's available spans belong to its own current-document projection and must first match the full source revision. They cannot be grafted onto this historical pin without a matching whole-document digest. The read-only span mapper is therefore attached to the existing MC renderer and follows Workbench's Unicode code-point/exact-source-slice contract. This limitation is independent-review accepted for this read-only stage.

## Changed product files

- `frontend/src/features/living-book/BookMarkdown.tsx`
- `frontend/src/pages/ReviewStudioPage.tsx`
- `frontend/src/styles.css`
- `frontend/src/test/BookMarkdownSourceSelection.test.tsx`
- `frontend/src/test/ReviewStudioPage.test.tsx`

Focused outcomes and non-runs: `AR-02-ADVERSARIAL-RESULTS.md`. No canonical book file, API owner or persistence schema changed.
