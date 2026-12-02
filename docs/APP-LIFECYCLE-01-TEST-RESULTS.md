# APP-LIFECYCLE-01 test and live qualification results

Date: 2 December 2026 (Europe/London)

## Live core status

`D:\tools\mc.bat status` reported all five core applications healthy and
PostgreSQL listening on 5432. The database check remained read-only.

| Service | Port | Final PID | Result |
| --- | ---: | ---: | --- |
| Worker | 7317 | 5232 | Healthy; Worker `/health` passed |
| Writer | 8010 | 17244 | Healthy; `/openapi.json` passed |
| Workbench | 7420 | 36780 | Healthy; root readiness passed |
| ALIVE | 8000 | 14092 | Healthy; `/api/v1/health` passed |
| Mission Control | 8790 | 11412 | Healthy; `/api/health` passed |

PIDs are observations from this qualification and are not persistent identity
guarantees.

## Commands exercised

- `D:\tools\mc.bat start`: started Worker, Writer, and ALIVE; correctly
  recognized Workbench and Mission Control as already running. All reached
  their configured readiness probes.
- `D:\tools\mc.bat restart workbench`: stopped the old verified instance,
  confirmed port 7420 release, started the current Workbench checkout and
  verified readiness.
- `D:\tools\mc.bat restart worker`, `writer`, `alive`: each confirmed the old
  listener stopped before starting the replacement and passing its health
  check.
- `D:\tools\mc.bat restart mission`: used Mission Control's existing
  self-restart endpoint and verified a different healthy process PID within
  10 seconds.
- After adding the graceful shutdown endpoint, `mc stop mission` received HTTP
  202 and verified the old PID exited and port 8790 was released in 3.8
  seconds.
- Workbench `stop` twice, `start` twice, then `status`: confirmed stop/start
  idempotence; the final instance was healthy.
- Started a disposable Python HTTP server on port 7421, queried Workbench
  status for that port, and confirmed the helper reported `CONFLICT` (exit 3)
  while leaving the unrelated listener running. The test process was then
  stopped by its verified PID and port release was confirmed. Repeated the
  setup for `stop` and verified the helper refused to terminate the unrelated
  listener (exit 3).
- After the restart, Workbench `/openapi.json` exposed all five
  `/api/conversations/{cid}/review-studio/proposals/...` routes: proposal
  status, Writer validation, approval, apply and undo.
- Final core status: all five core services healthy; PostgreSQL listening.
- Catalogue service launchers were added for Next, CoCoder, Work, Improve and
  Stephanie. Targeted lifecycle commands delegate through Mission Control's
  existing process manager.
- `mc status` reports optional catalogue services separately. Next's original
  port-8000 health response belonged to ALIVE, so `mc start next` refused to
  claim that listener. Next was then configured on port 8002; `mc restart next`
  replaced its managed process and verified `/openapi.json` on 8002. ALIVE
  remained healthy on 8000.
- Follow-up Next port fix: Next's module entry point now accepts `--port`; the
  Mission Control launch definition, browser URL and health URL use port 8002.
  `mc restart next` completed and reported managed/healthy; `/health` returned
  `service=next` at `http://127.0.0.1:8002/health`. ALIVE remained healthy on
  8000. The Next venv lacks pytest; a retry through Mission's venv could not
  collect `test_web_health.py` because Jinja2 is not installed there. No
  dependencies were installed as part of this port change.
- After the owner stopped Python processes, the original CoCoder launch
  definition timed out. Its command generated a walkthrough manifest for a
  clean, committed Mission repository and exited without binding port 8768.
  CoCoder's persistent `monitor dashboard` command was verified directly
  (HTTP 200), installed as the primary Mission Control launch definition, and
  written to the default application registry. Mission Control then completed
  `start`, `stop`, `start` and `restart`; CoCoder ended managed and healthy on
  port 8768.
- Work was rechecked after the process cleanup and is managed and healthy on
  port 8767. Improve was also started and is managed and healthy on port 8769.
- Stephanie remains unresolved. Its status records process exit code
  `3221225786` after the owner stopped Python processes; a subsequent Mission
  Control launch attempt returned HTTP 409, and there is no listener on port
  8001. It is not reported as healthy.
- Rein, CHECK and Video were checked in their project metadata: each defines a
  console script, and none was present as a persistent server in the Mission
  catalogue. No daemon was created for these CLI tools.

## Not run / remaining qualification

- Mission Control's Uvicorn entry point and shutdown route changed; the focused
  command `python -m pytest backend/tests/test_processes.py -q
  -k shutdown_endpoint` passed (2 passed, 11 deselected). Workbench Python
  source did not change, so no Workbench suite was run. No full
  backend/frontend suite was run.
- Startup timeout, slow shutdown timeout, stale-state recovery, ambiguous
  multiple-listener behavior and alternate-instance persistence isolation were
  not exercised. These need dedicated disposable harnesses before claiming
  complete adversarial coverage.
- Full `mc stop` completed in reverse order after the shutdown endpoint was
  deployed. `mc start` then restored all five core services in dependency order
  and verified readiness. PostgreSQL remained listening and untouched.
- Next, CoCoder, Work, Improve and Stephanie are optional catalogue services.
  Next (8002), CoCoder (8768), Work (8767) and Improve (8769) are verified
  healthy; Stephanie (8001) remains a launch failure with the HTTP 409 retry
  requiring diagnosis.
- The long Workbench `test_capability_resolution_corpus` was not run; it is
  deliberately deferred under `C:\Projects\writer\AGENTS.md` and is unrelated
  to launcher-only changes.
