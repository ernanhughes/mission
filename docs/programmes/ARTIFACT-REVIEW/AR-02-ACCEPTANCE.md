# AR-02 acceptance

## Verdict: CONDITIONAL PASS — narrow exact read-only paragraph selection accepted

The requested first source-aware selection workflow is implemented and demonstrated live. A complete supported paragraph in the actual ALIVE chapter can be selected; the UI presents the raw source substring, exact code-point span, path, capture reference and SHA. Unit/UI tests cover repeated passages, Unicode, CRLF, unsupported block classes, invalid digest, stale Writer identity, and owner failure/malformed states. No canonical write occurred.

| Requirement | Result |
|---|---|
| A. Exact source artifact identity | PASS — ALIVE project/chapter path, immutable capture reference and exact-source SHA are exposed. Writer source revision is separate. |
| B. Owner-provided paragraph/block spans | CONDITIONAL — ALIVE provides no span list. The existing shared BookMarkdown parser maps exact spans from the exact ALIVE body. Workbench's matching owner contract is documented but its current-document spans cannot be reused on a historical pin without identical whole-document revision. |
| C. Lossless source-to-render correspondence for supported constructs | PASS for supported prose paragraphs — spans refer to exact source slices, not rendered-text or DOM offsets. Unsupported blocks remain unmappable. |
| D. Complete paragraph selection | PASS — pointer and keyboard select the entire supported prose block. |
| E. Exact source text, span and revision | PASS — live demonstration displayed path, original Markdown, `[0, 556)` Unicode code-point offsets, ALIVE capture ID and digest. |
| F. Repeated paragraph disambiguation | PASS — repeated text receives distinct source spans. |
| G. Writer finding association | PASS at chapter level only — exact fingerprint/SHA equality matches the bytes; stale fingerprints remain unlinked. Findings are not represented as paragraph targets unless their chapter identity matches. |
| H. Stale, ambiguous and unsupported handling | PASS within scope — stale/malformed/unavailable states are explicit; duplicate text disambiguates by source span; ambiguous source chapter inventory fails closed; unsupported blocks have no selection control. |
| I. Live selection demonstration | PASS — actual Distillation chapter and passage selected in the live built app. |
| Read-only scope | PASS — no proposal/apply API, notes store or source mutation; only source and report GETs. |
| Workbench / Improve authority investigation | PASS for this stage — Workbench is candidate future chapter mutation authority; Improve remains scoped to its accepted corpus. Details in `AR-02-APPLY-AUTHORITY.md`. |
| Independent review | CONDITIONAL PASS — P1 unsupported fallback finding closed and re-reviewed. P2 Workbench span provider boundary accepted as a documented limitation for the ALIVE historical pin. |

## Conditions carried forward

- Selection is inspect-only. A later source consumer must re-read and compare document ID, revision, digest and exact text before acting.
- The source span mapper supports a narrow prose subset, not every Markdown, shortcode or embedded syntax.
- ALIVE's pinned capture is historical relative to current manuscript files. Matching bytes prove the captured content, not present-tree freshness.
- Live ALIVE outage/recovery was not injected; modeled failure and malformed cases are covered by focused frontend tests.
- The independent reviewer noted the source spans originate in the shared MC renderer because ALIVE does not provide spans; that is accepted for read-only inspection and must be revisited before mutation integration.

## Stage disposition

AR-02's defined initial reliable selection workflow is complete. Future work can consider the read-only historical artifact review item below. AR-03 remains pending; no AI drafting or inference was performed here.
