# AR-02 adversarial selection results

## Deterministic focused tests

| Case | Result | Evidence |
|---|---|---|
| Repeated identical paragraph text | PASS | Two rendered occurrences have different exact source offsets; the selected second occurrence returns its exact source substring. |
| Unicode and astral symbol offsets | PASS | Test includes `café 🧪`; offsets are checked by slicing the original JS string as Unicode code points and comparing the exact Markdown source. |
| CRLF input | PASS | Parser normalizes only its working view and maps the paragraph back to the exact original CRLF source substring and code-point offsets. |
| Keyboard selection | PASS | Enter selects the complete paragraph; source record uses the same mapping contract as pointer selection. |
| Supported versus unsupported blocks | PASS | Indented code, list/code blocks, setext and level-5 headings, raw HTML, `{{< ... >}}`/`{% ... %}` syntax, malformed table rows and nonprose blocks expose no selection control. |
| Missing/malformed digest | PASS | Invalid SHA-256 suppresses the selectable source control. |
| Writer hash mismatch | PASS | Review Studio leaves evidence unanchored when Writer fingerprint differs from the ALIVE chapter SHA. |
| ALIVE unavailable/malformed | PASS | Existing Review Studio tests show explicit unavailable and malformed states without substituting sample content. |
| Artifact deep link/context | PASS | Existing Review Studio tests cover query selection and changing chapters; Writer and Living Book neighbors cover preserved navigation behavior. |
| Live exact-slice demonstration | PASS | Real selected Distillation paragraph displayed its exact source text at `[0, 556)` and bound it to the ALIVE capture/SHA. |

## Commands and outcomes

- `npm run test -- --run src/test/BookMarkdownSourceSelection.test.tsx` — 4 tests passed, final Vitest duration 0.847s.
- `npm run test -- --run src/test/ReviewStudioPage.test.tsx` — 7 tests passed, final Vitest duration 1.87s.
- `npm run test -- --run src/test/WriterPage.test.tsx` — 9 tests passed, Vitest duration 1.51s.
- `npm run test -- --run src/test/LivingBookPage.test.tsx` — 4 tests passed, Vitest duration 2.22s. This shared-renderer compatibility suite exceeded the two-second budget; it was run once because AR-02 changes the common BookMarkdown component and was then marked `@vitest-long` for future routine-loop exclusion.
- `npm run build` — TypeScript and production Vite build passed. Existing warning remains for chunks above 500 kB.

No backend code changed, so backend tests were not run. No full frontend/backend suite, Workbench suite, ALIVE suite, Improve suite, or marked long corpus suite was run. Live ALIVE outage/recovery injection was intentionally skipped to avoid disrupting active services; modeled unavailable/malformed cases are deterministic UI tests, not live outage evidence.

## Independent review

Independent review initially found fallback blocks such as indented code and setext headings could be selected. The mapper was made conservative and focused adversarial tests were added. Follow-up review confirmed that finding closed and accepted the Workbench-span limitation as documented: Workbench spans are bound to its own current-document snapshot and cannot safely be joined to this historical ALIVE pin. The final review also confirmed unknown shortcode rejection and no remaining blocker in the reviewed cases.
