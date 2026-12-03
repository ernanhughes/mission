"""Bridge the Applications API to the shared, identity-checking core launcher."""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from mission_control.core.errors import CapabilityUnavailable, LaunchProblem

CORE_LIFECYCLE_APPLICATIONS = frozenset({"worker", "writer", "workbench", "alive", "mission"})
CoreAction = Literal["start", "stop", "restart", "status"]


@dataclass(frozen=True)
class CoreLifecycleStatus:
    application: str
    status: str
    ownership: str
    pid: int | None
    health: str
    readiness: str
    detail: str
    endpoint: str


def _powershell() -> str:
    system_root = os.environ.get("SystemRoot", r"C:\Windows")
    executable = Path(system_root) / "System32" / "WindowsPowerShell" / "v1.0" / "powershell.exe"
    if not executable.is_file():
        raise CapabilityUnavailable("Windows PowerShell is required for core service lifecycle control")
    return str(executable)


def _run(script: Path, application_id: str, action: CoreAction, timeout: float) -> subprocess.CompletedProcess[str]:
    command = [
        _powershell(),
        "-NoProfile",
        "-NonInteractive",
        "-File",
        str(script),
        "-Application",
        application_id,
        "-Action",
        action,
        "-Headless",
    ]
    if action == "status":
        command.append("-Json")
    flags = 0
    if os.name == "nt":
        flags = (
            subprocess.CREATE_NEW_PROCESS_GROUP
            | subprocess.CREATE_NO_WINDOW
        )
    environment = os.environ.copy()
    # A running Mission Control process can retain an older environment block
    # after the user updates this setting. Prefer the persisted user value
    # when the inherited Workbench path is missing or no longer exists.
    if application_id == "workbench" and os.name == "nt":
        current_value = environment.get("WORKBENCH_REPOSITORY", "").strip()
        current = Path(os.path.expandvars(current_value)) if current_value else None
        if current is None or not current.is_dir():
            try:
                import winreg

                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as key:
                    value, _ = winreg.QueryValueEx(key, "WORKBENCH_REPOSITORY")
                if Path(os.path.expandvars(value)).is_dir():
                    environment["WORKBENCH_REPOSITORY"] = value
            except (OSError, ImportError):
                pass
    try:
        # Use a file rather than a pipe: the PowerShell helper starts a long-
        # running child with inheritable handles, so a captured pipe may stay
        # open for the entire lifetime of the service and block communicate().
        with tempfile.TemporaryFile(mode="w+b") as output:
            completed = subprocess.run(
                command,
                cwd=script.parent.parent,
                env=environment,
                stdin=subprocess.DEVNULL,
                stdout=output,
                stderr=subprocess.STDOUT,
                timeout=timeout,
                check=False,
                creationflags=flags,
            )
            output.seek(0)
            stdout = output.read().decode("utf-8", "replace")
        return subprocess.CompletedProcess(command, completed.returncode, stdout, "")
    except subprocess.TimeoutExpired as exc:
        raise LaunchProblem(
            f"Core lifecycle {action} timed out for {application_id}",
            detail=f"The shared lifecycle command exceeded {timeout:g} seconds.",
        ) from exc
    except OSError as exc:
        raise LaunchProblem(f"Could not run core lifecycle {action}: {exc}") from exc


def run_core_lifecycle(
    repository_root: str | Path, application_id: str, action: CoreAction
) -> CoreLifecycleStatus:
    """Run one fixed core-service action through app-lifecycle.ps1.

    The allowlist prevents browser-provided IDs from becoming arbitrary shell
    invocations. The shared helper remains responsible for port conflicts,
    process identity, graceful stop, readiness, and instance state.
    """
    if application_id not in CORE_LIFECYCLE_APPLICATIONS:
        raise CapabilityUnavailable("This application is not managed by the core lifecycle helper")
    root = Path(repository_root).resolve()
    script = root / "scripts" / "app-lifecycle.ps1"
    if not script.is_file():
        raise CapabilityUnavailable(f"Core lifecycle helper is missing: {script}")
    timeout = 125.0 if action in {"start", "restart"} else 40.0
    result = _run(script, application_id, action, timeout)
    if result.returncode != 0:
        detail = (result.stdout + "\n" + result.stderr).strip()
        raise LaunchProblem(
            f"Core lifecycle {action} failed for {application_id} (exit {result.returncode})",
            detail=detail[-4000:] or "The shared lifecycle helper returned no diagnostic output.",
        )
    status_result = _run(script, application_id, "status", 15.0)
    text = status_result.stdout + "\n" + status_result.stderr
    try:
        fields = json.loads(status_result.stdout)
    except (json.JSONDecodeError, TypeError):
        fields = None
    if not isinstance(fields, dict):
        raise LaunchProblem(
            f"Could not read {application_id} lifecycle status",
            detail=text.strip()[-4000:],
        )
    return CoreLifecycleStatus(
        application=application_id,
        status=str(fields.get("status", "unknown")).casefold(),
        ownership=str(fields.get("ownership", "unknown")).casefold(),
        pid=int(fields["pid"]) if fields.get("pid") is not None else None,
        health=str(fields.get("health", "unknown")).casefold(),
        readiness=str(fields.get("readiness", "not_ready")).casefold(),
        detail=str(fields.get("detail", "")),
        endpoint=str(fields.get("health_url", "")),
    )
