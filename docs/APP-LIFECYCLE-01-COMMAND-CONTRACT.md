# APP-LIFECYCLE-01 command contract

## Core commands

Each core launcher accepts no arguments or `start` to start its service, plus
`stop`, `restart`, `status` and `help`:

| Application | Launcher | Default endpoint |
| --- | --- | --- |
| Worker | `C:\Projects\worker\worker.cmd` | `http://127.0.0.1:7317/health` |
| Writer | `C:\Projects\writer\writer.cmd` | `http://127.0.0.1:8010/openapi.json` |
| Workbench | `C:\Projects\workbench\workbench.cmd` | `http://127.0.0.1:7420/` |
| ALIVE | `C:\Projects\alive\alive.cmd` | `http://127.0.0.1:8000/api/v1/health` |
| Mission Control | `C:\Projects\mission\mission.cmd` | `http://127.0.0.1:8790/api/health` |

`D:\tools\mc.bat` supports `start`, `stop`, `restart`, `status`, and
`help`. A second argument targets one of `worker`, `writer`, `workbench`,
`alive`, `mission`, `next`, `cocoder`, `work`, `improve` or `stephanie`, for
example `mc restart workbench` or `mc status next`.

Startup order is Worker, Writer, Workbench, ALIVE, Mission Control. Shutdown
order is reversed. PostgreSQL on port 5432 is checked only; no `mc` operation
starts, stops, restarts, resets or migrates it. A missing PostgreSQL listener
is reported as an environment dependency failure.

## Ownership and readiness

The shared helper is `C:\Projects\mission\scripts\app-lifecycle.ps1`.
It records a PID, process start time, configured port, launch arguments and
repository under `%LOCALAPPDATA%\ApplicationLifecycle\instances`; stdout and
stderr logs are under `%LOCALAPPDATA%\ApplicationLifecycle\logs`.

Status distinguishes healthy, starting, unhealthy, stopped and conflicting
listeners. It checks both process identity (including repository path and
instance port) and an application-specific HTTP readiness endpoint. A
manually started process is controllable only when its identity is verifiable.
An unrelated port owner is reported as a conflict and is not stopped. Stale
state is reconciled against the recorded process start time and identity.

For managed Windows console processes, stop sends CTRL+BREAK to the verified
process group and the launcher independently verifies that the port is
released. `stop -Force` uses `taskkill /T /F` only after process identity has
been checked and only when explicitly supplied. Restart does not launch a new
instance unless follow-up status confirms the old listener is gone. Mission
Control uses its existing `/api/restart` self-restart endpoint and waits for a
healthy replacement PID. Normal Mission shutdown uses the loopback
`/api/shutdown` endpoint and waits for PID exit and port release.

## Existing command compatibility

- `worker.cmd serve` and Worker CLI passthrough remain available.
- `writer.cmd web`, `writer.cmd serve` and Writer CLI passthrough remain
  available.
- `workbench.cmd --port ...` and Workbench CLI passthrough remain available.
- `alive.cmd --host ... --port ...` and ALIVE CLI passthrough remain available.
- Mission Control's `--port`, `--rebuild`, `--no-browser` and `--dev` forms
  remain available.
- Worker alternate ports must be configured through `WORKER_PORT` or
  `WORKER_CONFIG`; the helper refuses a mismatched `-Port` rather than
  launching Worker on a port its own configuration does not use. Writer's web
  entry point currently fixes port 8010. Workbench, ALIVE and Mission Control
  accept supported port overrides.

## Other persistent application catalogue entries

Mission Control's catalogue also identifies Next (8002), CoCoder (8768), Work
(8767), Improve (8769) and Stephanie (8001) as persistent server launch
definitions. Their new per-project launchers delegate to the existing Mission
Control application catalogue and process manager through
`scripts/catalog-lifecycle.ps1`; they do not duplicate launch definitions.
`mc status` reports these optional services separately. Targeted actions require
Mission Control to be running. Stop/restart is permitted only for
Mission-Control-managed instances; external listeners are never terminated.

Next was moved to port 8002 to resolve its collision with ALIVE on port 8000.
The catalog lifecycle helper checks the listener command line against the
configured launch definition and reports a conflict rather than trusting a
matching health response. The catalogue also contains a command-only
AI Test Worker and disabled/non-service definitions; those are not treated as
web services here. Rein, CHECK and Video were not present in the current
catalogue response. Their project metadata defines `rein`, `check` and `video`
console scripts, not persistent web server launchers; no top-level CMD
launchers were found, so no daemon lifecycle was invented for them.
