# AR-01L-R1 live evidence

## Result: core source-backed path demonstrated; CONDITIONAL PASS

Evidence classes are kept separate: application source inspection, deterministic frontend tests, live HTTP/API responses, live browser observations, independent review and implementer assessment.

| Check | Result | Evidence class and details |
|---|---|---|
| Existing Mission Control startup | PASS | Live operational: `D:\tools\mc.bat --no-browser`; dependencies READY; MC listening at 8790. |
| Health | PASS | Live API: `/api/health` returned 200 / `ok`. |
| Review Studio route and real navigation shell | PASS | Live browser screenshot showed the Review Studio route and primary navigation. Direct route was used; clicking the nav item was not repeated live. |
| Command palette | TESTED | Deterministic UI test verifies palette command and route. Live palette invocation not repeated. |
| Real Writer artifacts | PASS | Live API/UI: persisted Writer workspace available; selected report `edit-20261127T204534922742Z-43659031edd8`; UI list contained actual book/chapter records. |
| Actual ALIVE chapter | PASS | Live API/UI: Distillation 06, 4,230 words, titled “Response-Based and Logit Distillation”; displayed in the existing BookMarkdown reader. |
| Exact artifact identity | PASS | Live API/UI: Writer fingerprint and ALIVE SHA-256 both `be204b098254b83b622e6e01849b2eb0c97e8f92955facdcd522b6034c8d8314`. |
| Source revision distinction | PASS | Live browser: Writer Git revision shown separately from ALIVE source mode `pinned`, capture ref `a632c716-f82b-42a0-85eb-e275caea0e96`, capture time 2026-11-19. Historical capture warning visible. |
| Writer findings | PASS | Live browser: one actual finding, `READABILITY.FRAGMENTATION`, with measured values and locator. Association is chapter-level exact-byte identity to the pinned capture; it is not shown as matching the current book tree. |
| Deep link | PASS | Live browser loaded `/review-studio?project=distillation&chapter=06-chapter.md` and rendered the selected chapter. Artifact switch and Writer return context are covered by focused frontend tests; link click not repeated live. |
| Exact paragraph selection | PASS | Live browser: selected first paragraph. Detail showed source `content/books/distillation/06-chapter.md`, Unicode code point span `[0, 556)`, 556 code points, ALIVE capture ref, SHA-256, and the complete original Markdown text. |
| Read-only guarantee | PASS | Live code/API observation: source and Writer requests were GET; selecting displayed a read-only record and did not issue a write request. UI states editing unavailable. |
| Unavailable/malformed recovery | TESTED / NOT LIVE-FAULTED | Focused tests cover unavailable ALIVE, malformed responses and stale Writer hash. Live service interruption/recovery was not injected because services were in use. |
| Actual screenshots | CAPTURED | Two live screenshots were emitted inline in the task transcript: source identity/content; and selected paragraph with exact span details. They are transcript evidence rather than checked-in binary files. |

## Source-version caveat

This qualification proves byte identity between the selected Writer chapter record and the pinned ALIVE chapter response. It does not prove that the pin is the current manuscript tree. The accepted historical investigation found the Writer report's 42 fingerprints match Git blobs at report revision `f46bc8aae958c7892d5db3c70bead10e3f5ceb6c` (42/42) and match present files 0/42. The current chapter file has a different hash. No Writer refresh was performed.

## Screenshot captions

1. **Live identity and chapter:** Mission Control Review Studio, selected Distillation 06 chapter, source metadata strip, ALIVE pinned capture and finding panel.
2. **Live source selection:** same real chapter, selected first paragraph, source path, `[0, 556)` span, exact source text, capture ref and SHA-256.

These are actual window screenshots from the live browser session, not mockups or test fixtures. The screenshot tool surfaced them in the task transcript; it did not provide a permitted local screenshot-file output path.
