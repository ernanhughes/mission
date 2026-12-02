# AR-03 — Editorial contract

Editorial actions are passage-scoped. The currently usable action is human manual refinement. AI actions (simplify, shorten, expand, readability, precision, narrative flow, explain, example, alternatives, critique-only, and custom instruction) are represented in the interface but unavailable until Worker route eligibility is verified.

An editorial candidate is a suggestion. The original source text is retained for comparison and exact-text export. No candidate is a Writer finding, accepted proposal, ALIVE representation, or authorization to mutate a manuscript. Export preserves the exact selected text and replacement under the Writer edits-file headings `Current Text:` and `Recommended Change:`.

The selection span is measured in Unicode code points against the ALIVE Markdown body representation. It is not a complete-file offset and must not be used as a canonical manuscript locator. The supplied SHA-256 is for the complete raw source file. The tuple of project, chapter, ALIVE capture reference, source path, and complete-file SHA identifies the displayed source representation; it does not establish that the current canonical file has the same content.
