# AR-01 test results

## Focused frontend checks

Command (from `C:\Projects\mission\frontend`):

```powershell
npm run build
npm run test -- --run src/test/ReviewStudioPage.test.tsx src/test/WriterPage.test.tsx src/test/LivingBookPage.test.tsx
```

The first focused run exposed a missing `ThemeProvider` in the new full-App route test and a text assertion mismatch. Both were test harness issues and were corrected. The initial rerun also checked ALIVE malformed response behavior; the page was hardened to reject a missing/invalid chapter inventory.

Final result after independent-review fixes: the production TypeScript/Vite build passed. The focused run passed: 3 test files, 20 tests (ReviewStudioPage, WriterPage and LivingBookPage). Review Studio coverage includes Writer source revision display, route/navigation, command palette, deep link selection and return context, exact-hash matching, stale association, unavailable sources, malformed Writer/ALIVE inventory and malformed ALIVE chapter content, and report dimension/measured evidence. Build printed the repository's large-chunk advisory; it did not fail.

Backend tests were not run because no backend code changed. Full frontend suite and all long tests were deliberately skipped. No model tests or inference were run.

## Non-test checks

- `git diff --check` and trailing-whitespace scan of AR-00/AR-01 Markdown.
- AR-01L listener checks found no Mission Control, Vite or ALIVE listener. A read-only PostgreSQL query and Writer/Git blob comparison are recorded in the AR-01L identity report. No service was started and no fixture was presented as live evidence. Live demo and screenshots remain outstanding.
