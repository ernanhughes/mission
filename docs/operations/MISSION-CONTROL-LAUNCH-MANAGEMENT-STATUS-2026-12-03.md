# Mission Control launch management status

**Date:** 3 December 2026  
**Scope:** Windows console focus bug, managed application lifecycle, and current service readiness.

## Executive summary

Managed application launches now request a hidden console window. The change covers Mission Control's registry process manager, the shared core-service lifecycle launcher, and Mission Control's backend self-restart endpoint. This is intended to prevent service consoles from appearing over the user's active app and stealing keyboard focus.

Mission Control has an extensible application registry and an **Applications** page at `/applications`. It displays registered applications and their status, and includes process history with PID, start time, command preview, and stop controls. Apps can be registered through the page using stored launch definitions.

The Applications page now controls both core services and catalogue applications. Worker, Writer, Workbench, ALIVE, and Mission Control Start/Stop/Restart actions use the shared `app-lifecycle.ps1` helper, which validates service identity and configured ports before it acts. Other registered catalogue apps continue through Mission Control's process manager. The distinction between those backends is internal; core services are presented in the page as managed and use the same controls. ALIVE and Workbench show Stop and Restart enabled while healthy.

## What changed

- `backend/mission_control/processes/manager.py`: added Windows `CREATE_NO_WINDOW` while preserving detached process-group ownership, logs, identity checks, and managed process records.
- `backend/mission_control/processes/core_lifecycle.py`: added a fixed-ID bridge from the Applications API to the shared core lifecycle helper, including hidden PowerShell invocation, bounded waits, identity-safe results, and stale Workbench environment recovery.
- `backend/mission_control/api/applications.py` and `backend/mission_control/registry/service.py`: routed core-service Start/Stop/Restart/Open/startup actions through the helper, marked healthy core services as Mission-managed, enabled Stop, and disabled duplicate Launch while running.
- `scripts/app-lifecycle.ps1`: core service launches now use `CREATE_NO_WINDOW` and retain the process group used by graceful CTRL+BREAK stop/restart.
- `scripts/app-lifecycle.ps1`: added headless output handling, suppressed console progress UI, made JSON status output machine-readable, and made Mission self-restart persist its replacement identity.
- `backend/mission_control/api/health.py`: Mission Control's self-restart process also uses hidden-window flags.
- `backend/tests/test_processes.py`: added Windows launch-flag assertions; the real-process launch test is marked `long` and `integration`.
- `docs/APP-LIFECYCLE-01-IMPLEMENTATION.md`: documented hidden launches.

The changes are committed on `main` and are being consolidated with the other application changes for push.

## Verification

- `D:\tools\mc.bat restart alive` completed successfully; ALIVE reached its configured health endpoint. Its managed Python process had `MainWindowHandle = 0`.
- Mission Control was stopped and started through `mc`; it returned healthy and managed on port 8790. Its process also had `MainWindowHandle = 0`.
- `D:\tools\mc.bat status` reported Worker, Writer, Workbench, ALIVE, and Mission Control healthy. PostgreSQL was check-only and listening.
- Through Mission Control's live Applications API, Workbench Stop, Start, and Restart all completed and passed readiness. Repeating Start returned the same PID, confirming the helper did not create a duplicate instance. The UI status then showed Workbench as managed with Launch disabled and Stop/Restart enabled.
- ALIVE and Workbench both appeared as managed in the live Applications registry with healthy state, Stop enabled, and Restart enabled.
- Workbench's saved User and Machine `WORKBENCH_REPOSITORY` values are `C:\Projects\workbench`; the directory exists. A status check with that value passed readiness at `http://127.0.0.1:7420/`.
- Focused process-manager tests: **9 passed, 7 deselected**. The directly relevant real-process launch/stop integration test passed earlier; live API Start/Stop/Restart checks were also performed against Workbench. No full backend or frontend suite was run.
- `git diff --check` passed.

## Remaining boundaries

The core lifecycle actions are available from the Applications page, but the process-history table still records detailed `ProcessInstance` rows for applications launched through the generic Mission Control process manager; core-service PID, logs, and identity remain in the shared lifecycle state/log store and are visible through `mc status`. If a core service's listener does not match the configured repository/command identity, the helper refuses to stop it. Stopping Mission Control itself makes the page unavailable until it is started again through `mc` or its launcher.

At the last `mc status`, all five core services were healthy and Workbench resolved to `C:\Projects\workbench`. Optional services Next, CoCoder, Work, and Improve were not listening; they were not part of this control change.
