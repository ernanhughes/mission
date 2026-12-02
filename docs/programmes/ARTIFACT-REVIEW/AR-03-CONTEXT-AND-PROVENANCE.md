# AR-03 — Context and provenance

The editorial workbench is anchored to the real chapter read through the existing ALIVE API. Its source identity includes project ID, chapter ID, source path, capture reference/time when supplied, source mode, and complete raw file SHA-256.

The renderer's selection offsets count Unicode code points in the decoded ALIVE Markdown body after front matter has been removed. CRLF normalization is mapped back to the original body. These offsets are distinct from raw-file byte offsets and whole-file code-point offsets. The selected text is displayed verbatim. No canonical paragraph ID is invented.

Writer's report and source revision are shown separately. A matching Writer fingerprint only links the report to that ALIVE representation; for a pinned capture it does not establish identity with current manuscript files. Historical captures remain historical. AR-03 does not reload, refresh, rebase, or silently mix a current source with a historical capture.

No passage text was sent to Worker in this stage. Browser-session drafts are keyed by the source representation and span, and are explicitly not durable server persistence.
