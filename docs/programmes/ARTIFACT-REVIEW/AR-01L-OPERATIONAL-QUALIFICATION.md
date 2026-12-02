# AR-01L operational qualification

## Decision: BLOCKED — normal startup conflicts with the no-database-change constraint

AR-01L was limited to read-only preflight and source inspection. I did not start or stop services, mutate a database, refresh Writer, alter book files, or run model/inference work.

### Observed runtime state

| Component | Observation |
|---|---|
| Mission Control backend | No listener on `127.0.0.1:8790`; health request was unavailable. |
| Mission Control Vite | No listener on `127.0.0.1:5173`. |
| ALIVE | No listener on `127.0.0.1:8000` (the configured default). |
| Writer | Mission Control consumes its persisted read model; no separate Writer HTTP endpoint is required by this integration. The report read model exists in PostgreSQL. |
| PostgreSQL | Loopback listener on port 5432; a read-only transaction succeeded against database `mc`; `schema_migrations` max version was 54. No SQL writes were issued. |
| Book source | `C:\books\distillation` exists, is clean at HEAD `826130c8b4ae9d5c083322dacbf4b9f66bd970af`, and contains the chapter files referenced by the persisted Writer report. |

Mission Control normal startup is `C:\Projects\mission\scripts\start.ps1` (static production frontend on port 8790). `scripts\dev.ps1` starts the same backend plus Vite. Inspection of `backend\mission_control\main.py` shows startup calls `apply_migrations`, `seed_defaults`, book and Writer registry synchronization, adapter status initialization, process reconciliation and blog synchronization. Monitoring is enabled by default. `scripts\start.ps1` also ensures data/log directories and may build the frontend. Therefore the normal start path can write to the configured database and reconcile processes; it is not safe to invoke against the protected database under this commission.

## Operator conditions to unblock

Provide a disposable PostgreSQL clone of the Mission Control database that retains the Writer `writer_editing_book` read model, and either an already-running approved ALIVE endpoint or an isolated operator-approved ALIVE runtime with the intended registered Distillation source. Confirm `MC_DSN` targets only that disposable clone and that ALIVE reads the intended book path. The current startup path then can be run as:

```powershell
Set-Location C:\Projects\mission
$env:MC_DSN = '<disposable Mission Control PostgreSQL clone DSN>'
$env:MISSION_CONTROL_MONITOR = '0'
.\scripts\start.ps1 -NoBrowser
```

Startup migrations, defaults and synchronization may write to that clone. Monitoring is disabled to avoid unrelated background refreshes. Do not point this command at the protected operational database under the current no-database-change instruction. Keep the ALIVE request path read-only. After startup, verify `/api/health`, `/api/writer/books`, `/api/living-book/projects/distillation`, and `/review-studio` before interacting with the page.

`MISSION_CONTROL_MONITOR=0` disables the periodic monitor; it does not skip startup `process_manager.reconcile_startup` or `_startup_blog_sync`. Those startup tasks still run and must be considered when choosing the isolated environment.

For live ALIVE content, the normal endpoint is `http://127.0.0.1:8000`; if the intended service is elsewhere, set `MISSION_CONTROL_ALIVE_URL` to its operator-approved loopback endpoint. No separate Writer server command is needed for this MC workspace: its source is the persisted report read model. Refreshing Writer is not part of this qualification because that would change report state and may invoke additional work.

## Revisions and dirty paths observed

| Repository | Branch / revision | Dirty paths observed |
|---|---|---|
| Mission Control | `main` / `90295020a30dfa886229c03b03486b4d0e1cc9a7` | Pre-existing `backend/mission_control/rein_data/rein_snapshot.json`; AR-01 files and this documentation. |
| Writer | `main` / `022fc74debcb0e15286fb727d055b5737a485ac3` | Pre-existing untracked `scripts/c07_admit.py`, `scripts/c07_build_handoff.py`, `tests/runtime/test_origin_contract.py`. |
| ALIVE | `main` / `9d317835247166bd13acf47abfb7b6e62a15a7dd` | Pre-existing untracked `alive.cmd`. |
| Workbench | `main` / `f2710bd0cb63583bbe0bd1a0a6b5f640d0760f60` | Pre-existing untracked `conversations/`, `instance.json`. |
| Improve | `main` / `de8294a59ac793554ce690f1d2cc109f8fb523e3` | Clean. |
| Distillation book | `main` / `826130c8b4ae9d5c083322dacbf4b9f66bd970af` | Clean. |

No repository revisions were changed during AR-01L. The persisted Distillation Writer report and exact identity comparison are described in `AR-01L-ARTIFACT-IDENTITY.md`.

## Independent review

The independent read-only follow-up returned **CONDITIONAL GO for the source-revision display and startup-side-effect documentation corrections**. It agreed that AR-01L remains BLOCKED until an isolated Mission Control database and approved live ALIVE source/runtime are available. It also confirmed that Writer's Git revision must not be presented as ALIVE's revision.

## Verification

This qualification used port/listener inspection, a read-only PostgreSQL transaction, Git metadata/blob reads, and source inspection. After the independent review identified that the source revision was not displayed, AR-01's Review Studio source strip was amended and its focused frontend neighbors were rerun: `ReviewStudioPage.test.tsx`, `WriterPage.test.tsx`, and `LivingBookPage.test.tsx` (20 tests passed); `npm run build` passed with the existing large-chunk advisory. Backend tests and full frontend suite were not run. Long suites were deliberately skipped. These checks do not count as live qualification.
