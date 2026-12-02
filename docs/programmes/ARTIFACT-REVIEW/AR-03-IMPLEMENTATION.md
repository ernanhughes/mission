# AR-03 — Implementation

Status: interactive editorial slice implemented; live AI acceptance blocked.

Review Studio now opens a selected ALIVE Markdown body paragraph in an editorial workbench. It provides an instruction field, manual revision field, original/revision comparison, browser-session save, and exact-text suggestion export. The operation selector lists the requested editorial actions. Generation and critic actions remain disabled because the available Worker evidence does not establish a safe eligible route.

The saved draft is keyed by project, chapter, ALIVE capture reference and source mode, complete source-file SHA-256, and body-relative selection span in `sessionStorage`. The selected-text SHA-256 is calculated and shown. It is browser-session persistence, not durable server storage. Navigation to a different source representation or selection receives a distinct key. The export uses Writer's bold `Current Text:` and `Recommended Change:` headings with matching Markdown fences sized to safely contain embedded backticks. Export is a suggestion file only.

The page reads the existing Writer workspace and ALIVE chapter endpoints. It does not write to ALIVE, Writer, Workbench, manuscript files, or a proposal store. It does not call a model or create synthetic candidates. Three live AI alternatives, independent critique, cost provenance, and durable draft persistence are not accepted in this stage because the live route gate is blocked.

## Verification

Focused frontend checks: `ReviewStudioPage.test.tsx` (9 passed; marked `@vitest-long` because it took 2.78 seconds) and `BookMarkdownSourceSelection.test.tsx` (4 passed). Build: `npm run build`. `LivingBookPage.test.tsx` remains marked `@vitest-long` and was deliberately skipped in this AR-03 loop; its renderer was already exercised in the prior accepted AR-02 loop.
