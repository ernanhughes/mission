# APP-LIFECYCLE-01 implementation record

## Outcome

Implemented a shared Windows lifecycle helper for the five requested core
applications and routed their standard launcher commands through it. Added
catalogue-backed lifecycle launchers for the additional persistent Next,
CoCoder, Work, Improve and Stephanie services. Extended `D:\tools\mc.bat` with
full core-environment and targeted start, stop, restart and status commands.
Existing application-specific CLI forms remain available.

The core helper is `scripts/app-lifecycle.ps1`; catalogue-backed services use
`scripts/catalog-lifecycle.ps1` and Mission Control's existing process manager.
The core helper records process identity and instance state, redirects service
logs, checks health, reports progress, and refuses to stop an unrelated
process occupying the expected port. Mission Control restart uses its existing
graceful self-restart endpoint; Mission Control stop now uses its new bounded
`/api/shutdown` endpoint and Uvicorn `should_exit` signal. All core services
were stopped in reverse order and started in dependency order during live
qualification.

All managed service processes are created without a console window. The
catalogue process manager and Mission Control's self-restart endpoint combine
`CREATE_NO_WINDOW` with detached process-group ownership; the core lifecycle
helper does the same while retaining its identity-checked CTRL+BREAK stop and
restart flow. Logs and readiness checks remain managed by Mission Control/the
shared lifecycle helper.

Core services registered in Mission Control's Applications page now route
Start, Stop, Restart, Open and startup-profile activation through the shared
`app-lifecycle.ps1` helper. This avoids launching a second copy through the
generic process manager. The helper remains responsible for configured ports,
readiness, PID/process identity validation, graceful shutdown, and refusing a
mismatched port owner. Workbench lifecycle resolution prefers its persisted
user setting when Mission Control has inherited an old environment block.
Headless helper invocations keep their console hidden while sending diagnostics
through a redirected output file; this avoids PowerShell 5 console-host errors
and pipe handles inherited by long-running service children.

## Process and configuration decisions

- Process identity matches repository command lines as well as executable
  paths. On this machine, Windows reports the underlying global/uv Python
  executable for some repository virtual-environment launches; checking only
  `ExecutablePath` falsely classified those instances as unrelated.
- A controlled stop signal can terminate the verified app process group before
  the PowerShell helper prints its final message. The `.cmd` wrapper therefore
  re-queries runtime status; it reports stopped only when status confirms the
  listener is gone. Restart refuses to proceed when a listener remains or
  status is ambiguous.
- Worker and Writer have configuration-specific default port restrictions;
  Workbench, ALIVE and Mission accept their existing port arguments.
- PostgreSQL remains check-only. No database or manuscript content was
  modified as part of lifecycle qualification.

## Deliberately not standardized in this pass

Next initially shared ALIVE's port 8000. Next's web entry point now accepts a
port argument, and its catalogue definition uses port 8002. The catalog-backed
status verifies the live process identity and health on that configured port.
Rein, CHECK and Video do not appear in the live catalogue response and are
console-script utilities, so no daemon lifecycle was added for them.

ARTIFACT-REVIEW remains suspended. No Review Studio proposal was applied and no
canonical manuscript was changed.
