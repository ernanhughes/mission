# CHECK-05 — Results

Baseline: `C:\Projects\check` @ 61cf259; `C:\Projects\mission` main @ f870f9b
(+1 pre-existing untracked author file, untouched). No pushes, nothing
committed. Backend tests run with the mission venv; CHECK_DSN pointed at the
real check DB (read-only use); CHECK_TEST_DSN at the disposable check_test DB
for seeded data. Production MC on :8790 untouched throughout (verified serving
before and after; it 404s `/api/check/*` on the old bundle, as expected).

## What was built

- `backend/mission_control/api/check.py` (~700 lines): read-only Check
  observability + guarded operations. Endpoints:
  `GET /api/check/status|overview|repositories|repositories/{name}|findings|findings/{id}|repairs|repairs/{id}|history|reports/latest|reports/{run_id}(|/file)|config|qualifications|costs/summary`,
  `POST /api/check/runs|runs/resume|schedule/pause|schedule/enable`.
  No PUT/PATCH/DELETE. No apply endpoint (deliberate; see below).
- `main.py`: +2 lines (import + `include_router`).
- `frontend/src/pages/CheckPage.tsx` + 6 tabs (Overview/Repositories/Findings/
  Repairs/History/Settings), nav entry (BadgeCheck icon, Engines group),
  route, `types/check.ts`.
- `backend/tests/test_check_api.py`: 9 tests (status unavailable/available,
  overview counts, repo list + filters, finding detail 404/422, repairs
  split, history pagination + report constraints, config secrecy, dispatch
  validation + busy-lock + mocked spawn, schedule scoping, cost aggregation).
- `frontend/src/test/CheckPage.test.tsx`: 5 tests (render, unavailable state,
  tabs, dispatch payload, no-apply statement).

## Key design points (all verified in code, not just claimed)

- Check remains the sole writer of its ledger: MC never UPDATES/DELETES/INSERTS
  into it. Reads use read-only transactions with short timeouts.
- Finding IDs validated (`CHK-[0-9A-F]{12}`), run IDs validated
  (`YYYY-MM-DD_HHMMSS`), repo names allowlisted against Check's own config.
- Reports constrained to the run directory (`is_within` check); no arbitrary
  filesystem access.
- Dispatch validates repos against Check's `include` list; single-run lock is
  checked pre-spawn (409 when held); Check's own lock remains authoritative.
- No apply endpoint: verified repairs are shown as PENDING with their evidence;
  the UI states explicitly that applying requires out-of-band authorization.
- Schedule controls address exactly one task name ("Check daily engineering
  review"); verified in tests to only ever pass `/TN <that name>`.
- Secrets never surface: DSN names referenced, values never read into responses
  (tested with a canary value).
- Unknown costs stay unknown (`null`), never zero-filled.
- Failures degrade to `available:false` envelopes; a server-side warning log
  was added after a transient outage proved the client envelope alone is not
  diagnosable.

## Verification status

- Backend: 9/9 new tests pass (`exe_9392922b325e4b7f`); neighboring
  `test_integration_api` 5 passed. Reran after every fix.
- Frontend: 5/5 new tests pass; `tsc -b` clean; `vite build` clean (1.62s).
- Browser: Playwright/Chromium against an isolated instance on :8791 with the
  REAL check ledger (read-only). All six tabs captured at 1440px + narrow
  390px, zero console/page errors every pass. Screenshots under
  `C:\Users\ernan\AppData\Local\Temp\check-mc-browser\`.
- Live dispatch: covered by mocked-spawn tests (validation + 409 + env
  passthrough). No live Check run dispatched from MC; no repair applied from
  MC (no such control exists); real scheduled task never toggled (mocked
  only); production Check DB never written by tests (check_test used
  throughout).
- Deliberately NOT done: applying a repair from MC, toggling the real
  scheduled task, writing to the production Check DB from tests.

## Hand-over notes

- `backend/mission_control/rein_data/rein_snapshot.json` shows as modified
  but is NOT part of this milestone: it tracks author/prod-side REIN activity
  (C10Q-R1) and was left untouched.
- Production MC (:8790) verified healthy at the end (`/api/health ok`); the
  verification instance (:8791) was stopped. Nothing committed, nothing
  pushed — ready for independent review.

## Live-data bugs found during verification (all fixed, tests still green)

Real-ledger verification caught four bugs the seeded tests missed:

1. `GET /overview` selected `commits_reviewed, files_reviewed`, which do not
   exist in the real `runs` table (per-file counts live in the run report,
   not the ledger). The endpoint returned `available:false` against real data
   while tests passed. Fixed: select only real ledger columns
   (`hours, repos_discovered, repos_reviewed, findings, fixed_verified,
   pending, unresolved, tests_passed, tests_failed, ai_calls, ai_cost_usd`).
2. `_attention_items` selected `id, finished_at` from `runs` but read
   `row['status']` → KeyError swallowed the interrupted-run warning.
   Fixed: select `status` too; the interrupted `2026-11-30_182706` run now
   correctly surfaces under "Needs attention".
3. `_repair_counts` counted every OPEN finding as a "failed" repair, so the
   Overview claimed 33 failed repairs while the Repairs tab (correctly
   filtered to `repair_commit IS NOT NULL`) was empty. Fixed: count over
   actual repair candidates only; prod now honestly reports all zeros.
4. `active_run` used raw `.lock` existence, so a stale lock from a dead PID
   (39656, gone) reported "active: yes". Fixed: PID-aware `_check_lock()`;
   prod correctly reports `active_run: false` with the stale file present.
   Dispatch path already used the PID-aware check; only the indicator lied.
