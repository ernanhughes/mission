#requires -Version 5.1
[CmdletBinding()]
param(
    [Parameter(Mandatory)] [ValidateSet('worker','writer','workbench','alive','mission')] [string]$Application,
    [Parameter(Mandatory)] [ValidateSet('start','stop','restart','status','help')] [string]$Action,
    [int]$Port,
    [switch]$Force,
    [switch]$Json,
    [switch]$Headless
)

$ErrorActionPreference = 'Stop'
if ($Headless) { $ProgressPreference = 'SilentlyContinue' }
. (Join-Path $PSScriptRoot 'app-lifecycle-identity.ps1')
$name = $Application.ToLowerInvariant()
$lifecycleRoot = Join-Path $env:LOCALAPPDATA 'ApplicationLifecycle'
$stateRoot = Join-Path $lifecycleRoot 'instances'
$logRoot = Join-Path $lifecycleRoot 'logs'
New-Item -ItemType Directory -Force -Path $stateRoot,$logRoot | Out-Null

# PowerShell 5's ConsoleHost may throw from Write-Host when CREATE_NO_WINDOW
# is used. Route headless lifecycle output through its redirected stdout pipe;
# preserve the standard coloured console output for interactive invocations.
function Write-Host {
    param(
        [Parameter(Position=0)] [AllowNull()] [object]$Object,
        [ConsoleColor]$ForegroundColor,
        [ConsoleColor]$BackgroundColor,
        [switch]$NoNewline
    )
    if ($Headless) {
        if ($NoNewline) { [Console]::Out.Write([string]$Object) }
        else { [Console]::Out.WriteLine([string]$Object) }
        return
    }
    $forward = @{ Object = $Object }
    if ($PSBoundParameters.ContainsKey('ForegroundColor')) { $forward.ForegroundColor = $ForegroundColor }
    if ($PSBoundParameters.ContainsKey('BackgroundColor')) { $forward.BackgroundColor = $BackgroundColor }
    if ($NoNewline) { $forward.NoNewline = $true }
    Microsoft.PowerShell.Utility\Write-Host @forward
}

if (-not ('ApplicationLifecycle.NativeProcess' -as [type])) {
    Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
using System.Text;

namespace ApplicationLifecycle {
    public static class NativeProcess {
        [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
        public struct STARTUPINFO {
            public int cb;
            public string lpReserved;
            public string lpDesktop;
            public string lpTitle;
            public int dwX, dwY, dwXSize, dwYSize, dwXCountChars, dwYCountChars;
            public int dwFillAttribute;
            public int dwFlags;
            public short wShowWindow, cbReserved2;
            public IntPtr lpReserved2, hStdInput, hStdOutput, hStdError;
        }
        [StructLayout(LayoutKind.Sequential)]
        public struct PROCESS_INFORMATION {
            public IntPtr hProcess, hThread;
            public int dwProcessId, dwThreadId;
        }
        [StructLayout(LayoutKind.Sequential)]
        public struct SECURITY_ATTRIBUTES {
            public int nLength;
            public IntPtr lpSecurityDescriptor;
            [MarshalAs(UnmanagedType.Bool)] public bool bInheritHandle;
        }
        [DllImport("kernel32.dll", SetLastError=true, CharSet=CharSet.Unicode)]
        public static extern IntPtr CreateFileW(string name, uint access, uint share,
            ref SECURITY_ATTRIBUTES security, uint creation, uint flags, IntPtr template);
        [DllImport("kernel32.dll", SetLastError=true)]
        public static extern uint SetFilePointer(IntPtr file, int distance, IntPtr high, uint method);
        [DllImport("kernel32.dll", SetLastError=true, CharSet=CharSet.Unicode)]
        public static extern bool CreateProcessW(string application, StringBuilder commandLine,
            IntPtr processAttributes, IntPtr threadAttributes, bool inheritHandles,
            uint creationFlags, IntPtr environment, string currentDirectory,
            ref STARTUPINFO startup, out PROCESS_INFORMATION information);
        [DllImport("kernel32.dll", SetLastError=true)] public static extern bool CloseHandle(IntPtr handle);
        [DllImport("kernel32.dll", SetLastError=true)] public static extern bool FreeConsole();
        [DllImport("kernel32.dll", SetLastError=true)] public static extern bool AttachConsole(uint processId);
        [DllImport("kernel32.dll", SetLastError=true)] public static extern bool GenerateConsoleCtrlEvent(uint eventType, uint processGroupId);
        [DllImport("kernel32.dll", SetLastError=true)] public static extern bool SetConsoleCtrlHandler(IntPtr handler, bool add);
        [DllImport("kernel32.dll", SetLastError=true)] public static extern IntPtr GetStdHandle(int handle);
        [DllImport("kernel32.dll", SetLastError=true)] public static extern bool DuplicateHandle(
            IntPtr sourceProcess, IntPtr sourceHandle, IntPtr targetProcess, out IntPtr targetHandle,
            uint access, bool inherit, uint options);
        [DllImport("kernel32.dll")] public static extern IntPtr GetCurrentProcess();

        public static int Start(string executable, string arguments, string cwd, string stdoutPath, string stderrPath, string environmentBlock) {
            SECURITY_ATTRIBUTES sa = new SECURITY_ATTRIBUTES { nLength = Marshal.SizeOf(typeof(SECURITY_ATTRIBUTES)), bInheritHandle = true };
            const uint GENERIC_READ = 0x80000000, GENERIC_WRITE = 0x40000000;
            const uint FILE_SHARE_READ = 1, FILE_SHARE_WRITE = 2, OPEN_ALWAYS = 4, OPEN_EXISTING = 3, FILE_ATTRIBUTE_NORMAL = 0x80;
            IntPtr input = CreateFileW("NUL", GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE, ref sa, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, IntPtr.Zero);
            IntPtr output = CreateFileW(stdoutPath, GENERIC_WRITE, FILE_SHARE_READ | FILE_SHARE_WRITE, ref sa, OPEN_ALWAYS, FILE_ATTRIBUTE_NORMAL, IntPtr.Zero);
            IntPtr error = CreateFileW(stderrPath, GENERIC_WRITE, FILE_SHARE_READ | FILE_SHARE_WRITE, ref sa, OPEN_ALWAYS, FILE_ATTRIBUTE_NORMAL, IntPtr.Zero);
            if (input == new IntPtr(-1) || output == new IntPtr(-1) || error == new IntPtr(-1)) throw new System.ComponentModel.Win32Exception(Marshal.GetLastWin32Error());
            SetFilePointer(output, 0, IntPtr.Zero, 2); SetFilePointer(error, 0, IntPtr.Zero, 2);
            STARTUPINFO si = new STARTUPINFO();
            si.cb = Marshal.SizeOf(typeof(STARTUPINFO));
            si.dwFlags = 0x00000001 | 0x00000100; // STARTF_USESHOWWINDOW | STARTF_USESTDHANDLES
            si.wShowWindow = 0; // SW_HIDE
            si.hStdInput = input; si.hStdOutput = output; si.hStdError = error;
            PROCESS_INFORMATION pi;
            string command = "\"" + executable + "\"" + (String.IsNullOrEmpty(arguments) ? "" : " " + arguments);
            IntPtr environment = Marshal.StringToHGlobalUni(environmentBlock);
            bool ok = CreateProcessW(executable, new StringBuilder(command), IntPtr.Zero, IntPtr.Zero,
                true, 0x08000000 | 0x00000200 | 0x00000400, environment, cwd, ref si, out pi); // CREATE_NO_WINDOW | NEW_PROCESS_GROUP | UNICODE_ENVIRONMENT
            int errorCode = Marshal.GetLastWin32Error();
            Marshal.FreeHGlobal(environment);
            CloseHandle(input); CloseHandle(output); CloseHandle(error);
            if (!ok) throw new System.ComponentModel.Win32Exception(errorCode);
            CloseHandle(pi.hThread); CloseHandle(pi.hProcess);
            return pi.dwProcessId;
        }

        public static bool BreakGroup(int processGroupId, out int errorCode) {
            SetConsoleCtrlHandler(IntPtr.Zero, true);
            FreeConsole();
            bool attached = AttachConsole((uint)processGroupId);
            if (!attached) { errorCode = Marshal.GetLastWin32Error(); SetConsoleCtrlHandler(IntPtr.Zero, false); return false; }
            bool sent = GenerateConsoleCtrlEvent(1, (uint)processGroupId); // CTRL_BREAK_EVENT
            errorCode = sent ? 0 : Marshal.GetLastWin32Error();
            FreeConsole();
            SetConsoleCtrlHandler(IntPtr.Zero, false);
            return sent;
        }
    }
}
'@
}

function Get-WorkerPort {
    $config = if ($env:WORKER_CONFIG) { $env:WORKER_CONFIG } else { Join-Path $env:USERPROFILE '.config\worker\config.json' }
    if ($env:WORKER_PORT) { return [int]$env:WORKER_PORT }
    if (Test-Path -LiteralPath $config) {
        try { return [int](Get-Content -Raw -LiteralPath $config | ConvertFrom-Json).server.port } catch { throw "Worker config has no valid server.port: $config" }
    }
    return 7317
}

function Resolve-Config {
    $root = "C:\Projects\$name"
    if ($name -eq 'workbench') {
        # A long-running parent process can retain an old environment block
        # after the user updates this setting. Prefer the persisted user value,
        # then the machine value, and finally the inherited process value.
        $configuredValues = @(
            [Environment]::GetEnvironmentVariable('WORKBENCH_REPOSITORY','User'),
            [Environment]::GetEnvironmentVariable('WORKBENCH_REPOSITORY','Machine'),
            $env:WORKBENCH_REPOSITORY
        )
        $configuredRoot = $null
        foreach ($candidate in $configuredValues) {
            if (-not $candidate) { continue }
            $expanded = [Environment]::ExpandEnvironmentVariables([string]$candidate).TrimEnd('\')
            if ([System.IO.Path]::IsPathRooted($expanded) -and
                (Test-Path -LiteralPath $expanded -PathType Container)) {
                $configuredRoot = $expanded
                break
            }
        }
        if (-not [System.IO.Path]::IsPathRooted($configuredRoot) -or
            -not (Test-Path -LiteralPath $configuredRoot -PathType Container)) {
            throw 'WORKBENCH_REPOSITORY must name an existing absolute Workbench repository directory.'
        }
        $root = $configuredRoot
        # A long-running shell may carry stale Workbench state. Persisted User
        # (then Machine) values are authoritative for the managed service, so a
        # restart does not silently fall back to a different home or book root.
        foreach ($variable in @('WORKBENCH_HOME','WORKBENCH_BOOK_ROOT','WORKBENCH_PROJECT','WORKBENCH_BOOKS_ROOT')) {
            $persisted = [Environment]::GetEnvironmentVariable($variable,'User')
            if (-not $persisted) { $persisted = [Environment]::GetEnvironmentVariable($variable,'Machine') }
            if ($persisted) { Set-Item -Path "Env:$variable" -Value $persisted }
        }
    }
    $defaultPort = switch ($name) {
        worker { Get-WorkerPort }
        writer { 8010 }
        workbench { 7420 }
        alive { 8000 }
        mission { 8790 }
    }
    $selectedPort = if ($Port) { $Port } else { $defaultPort }
    if ($selectedPort -lt 1 -or $selectedPort -gt 65535) { throw "Invalid port: $selectedPort" }
    if ($name -eq 'worker' -and $selectedPort -ne $defaultPort) { throw "Worker is configured for port $defaultPort. Set WORKER_PORT or WORKER_CONFIG for an alternate instance; this launcher will not start on a mismatched port." }

    switch ($name) {
        worker {
            $bun = (Get-Command bun.exe -ErrorAction Stop).Source
            $exe = $bun
            $args = @((Join-Path $root 'src\cli\cli.ts'), 'serve')
            $health = "http://127.0.0.1:$selectedPort/health"
            $identity = 'worker'
        }
        writer {
            if ($selectedPort -ne 8010) { throw 'Writer web currently configures port 8010 in writer_web.__main__; an alternate port is not supported by this launcher.' }
            $exe = Join-Path $root 'venv\Scripts\writer-web.exe'
            $args = @()
            $health = 'http://127.0.0.1:8010/openapi.json'
            $identity = 'writer'
        }
        workbench {
            $exe = Join-Path $root '.venv\Scripts\python.exe'
            $args = @('-m','workbench','--port',"$selectedPort")
            $health = "http://127.0.0.1:$selectedPort/"
            $identity = 'workbench'
        }
        alive {
            $exe = Join-Path $root '.venv\Scripts\python.exe'
            $args = @('-m','alive.server','--host','127.0.0.1','--port',"$selectedPort")
            $health = "http://127.0.0.1:$selectedPort/api/v1/health"
            $identity = 'alive'
        }
        mission {
            $exe = Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe'
            $args = @('-NoProfile','-File',(Join-Path $root 'scripts\start.ps1'),'-Port',"$selectedPort",'-NoBrowser')
            $health = "http://127.0.0.1:$selectedPort/api/health"
            $identity = 'mission'
        }
    }
    if (-not (Test-Path -LiteralPath $exe)) { throw "Application executable not found: $exe" }
    if (-not (Test-Path -LiteralPath $root -PathType Container)) { throw "Application root not found: $root" }
    return [pscustomobject]@{ Name=$name; Root=$root; Port=$selectedPort; Executable=$exe; Arguments=$args; HealthUrl=$health; Identity=$identity }
}

function Quote-Argument([string]$value) {
    if ($value -notmatch '[\s"]') { return $value }
    $escaped = $value -replace '(\\*)"','$1$1\"'
    $escaped = $escaped -replace '(\\+)$','$1$1'
    return '"' + $escaped + '"'
}

function Get-StatePath($config) { Join-Path $stateRoot ("{0}-{1}.json" -f $config.Name,$config.Port) }
function Get-LogPath($config,[string]$stream) { Join-Path $logRoot ("{0}-{1}.{2}.log" -f $config.Name,$config.Port,$stream) }

function Get-ProcessInfo([int]$processId) {
    if ($processId -le 0) { return $null }
    return Get-CimInstance Win32_Process -Filter "ProcessId = $processId" -ErrorAction SilentlyContinue
}

function Get-Listener([int]$selectedPort) {
    $rows = @(Get-NetTCPConnection -LocalPort $selectedPort -State Listen -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique)
    if ($rows.Count -gt 1) { return [pscustomobject]@{ Conflict=$true; Pids=$rows; Pid=0 } }
    if ($rows.Count -eq 1) { return [pscustomobject]@{ Conflict=$false; Pids=$rows; Pid=[int]$rows[0] } }
    return [pscustomobject]@{ Conflict=$false; Pids=@(); Pid=0 }
}

function Test-ProcessIdentity($config,$processInfo,$state) {
    if (-not $processInfo) { return $false }
    $path = [string]$processInfo.ExecutablePath
    $cmd = ([string]$processInfo.CommandLine).Replace('/','\')
    $root = $config.Root.TrimEnd('\')
    switch ($config.Name) {
        worker { return (($path -match 'bun\.exe$') -and ($cmd -match [regex]::Escape((Join-Path $root 'src\cli\cli.ts')))) }
        writer { return (($path -like "$root\venv\Scripts\*") -or ($cmd -like "*$root\venv\Scripts\writer-web.exe*")) }
        workbench {
            $processLookup = { param($processId) Get-ProcessInfo ([int]$processId) }
            $ownerLookup = {
                param($process)
                $owner = Invoke-CimMethod -InputObject $process -MethodName GetOwner -ErrorAction Stop
                if ($owner.ReturnValue -ne 0) { return '' }
                return ('{0}\{1}' -f $owner.Domain, $owner.User)
            }
            return Test-WorkbenchProcessIdentity -Root $root -Port $config.Port `
                -Listener $processInfo -ProcessLookup $processLookup -OwnerLookup $ownerLookup
        }
        alive { return ((($path -like "$root\.venv\Scripts\*") -or ($cmd -like "*$root\.venv\Scripts\python.exe*")) -and ($cmd -match '(^|\s)-m\s+alive\.server(\s|$)') -and ($cmd -match "--port\s+$($config.Port)(\s|$)")) }
        mission {
            if ($state -and $processInfo.ProcessId -eq $state.pid) {
                $launcher = ($path -like "$root\*") -or ($cmd -like "*$root\scripts\start.ps1*")
                $managedPythonChild = ($cmd -like "*$root\.venv\Scripts\python.exe*") -and
                    ($cmd -match '(^|\s)-m\s+mission_control(\s|$)') -and
                    ($cmd -match "--host\s+127\.0\.0\.1(\s|$)") -and
                    ($cmd -match "--port\s+$($config.Port)(\s|$)")
                return ($launcher -or $managedPythonChild)
            }
            return (($path -like "$root\.venv\Scripts\*") -or ($cmd -like "*$root\.venv\Scripts\python.exe*")) -and ($cmd -match '(^|\s)-m\s+mission_control(\s|$)') -and ($cmd -match "--port\s+$($config.Port)(\s|$)")
        }
    }
    return $false
}

function Test-Health($config) {
    try {
        $response = Invoke-WebRequest -UseBasicParsing -Uri $config.HealthUrl -TimeoutSec 3 -ErrorAction Stop
        if ($response.StatusCode -lt 200 -or $response.StatusCode -ge 400) { return $false }
        switch ($config.Identity) {
            worker {
                $data = $response.Content | ConvertFrom-Json
                return ($data.status -eq 'ready' -and [string]$data.version -ne '' -and $data.executors.Count -gt 0)
            }
            writer {
                $data = $response.Content | ConvertFrom-Json
                return ([string]$data.info.title -match 'Writer')
            }
            workbench { return ($response.Content -match '<title>Workbench</title>') }
            alive { return ($response.StatusCode -eq 200) }
            mission {
                $data = $response.Content | ConvertFrom-Json
                return ($data.status -eq 'ok' -or $data.status -eq 'healthy' -or $data.status -eq 'ready')
            }
        }
    } catch { return $false }
    return $false
}

function Get-Runtime($config) {
    $statePath = Get-StatePath $config
    $state = if (Test-Path -LiteralPath $statePath) { try { Get-Content -Raw -LiteralPath $statePath | ConvertFrom-Json } catch { $null } } else { $null }
    $listener = Get-Listener $config.Port
    if ($listener.Conflict) { return [pscustomobject]@{ status='conflict'; pid=$null; process=$null; state=$state; detail="Multiple listeners detected on port $($config.Port)." } }
    if ($listener.Pid) {
        $proc = Get-ProcessInfo $listener.Pid
        if (-not (Test-ProcessIdentity $config $proc $state)) {
            return [pscustomobject]@{ status='conflict'; pid=$listener.Pid; process=$proc; state=$state; detail="Port $($config.Port) is owned by a process that does not match $($config.Name)." }
        }
        $healthy = Test-Health $config
        $owned = $false
        if ($state) {
            $launcher = Get-ProcessInfo ([int]$state.pid)
            $stateMatches = $launcher -and ([string]$state.process_start_utc -eq [string]$launcher.CreationDate.ToUniversalTime().ToString('o'))
            $ancestor = $proc
            while ($ancestor -and [int]$ancestor.ParentProcessId -gt 0 -and [int]$ancestor.ProcessId -ne [int]$state.pid) { $ancestor = Get-ProcessInfo ([int]$ancestor.ParentProcessId) }
            $descendant = $ancestor -and [int]$ancestor.ProcessId -eq [int]$state.pid
            $owned = $stateMatches -and ($descendant -or ([int]$state.pid -eq $listener.Pid))
        }
        return [pscustomobject]@{ status=$(if ($healthy) {'healthy'} else {'unhealthy'}); pid=$listener.Pid; process=$proc; state=$state; ownership=$(if ($owned) {'managed'} else {'manual'}); detail=$(if ($healthy) {'Readiness probe passed.'} else {'Process owns the port but readiness probe failed.'}) }
    }
    if ($state) {
        $proc = Get-ProcessInfo ([int]$state.pid)
        $matches = $false
        if ($proc) {
        $created = $proc.CreationDate.ToUniversalTime().ToString('o')
            $launcher = Get-ProcessInfo ([int]$state.pid)
            $launcherMatches = $launcher -and ($created -eq [string]$state.process_start_utc)
            $matches = $launcherMatches -and (Test-ProcessIdentity $config $proc $state)
        }
        if ($matches) { return [pscustomobject]@{ status='starting'; pid=[int]$state.pid; process=$proc; state=$state; ownership='managed'; detail='Managed process is running but has not opened its configured port.' } }
        Remove-Item -LiteralPath $statePath -Force -ErrorAction SilentlyContinue
    }
    return [pscustomobject]@{ status='stopped'; pid=$null; process=$null; state=$state; ownership='none'; detail='No matching process is listening.' }
}

function Wait-Ready($config,[int]$timeoutSeconds) {
    $started = [Diagnostics.Stopwatch]::StartNew()
    $next = 0
    while ($started.Elapsed.TotalSeconds -lt $timeoutSeconds) {
        $runtime = Get-Runtime $config
        if ($runtime.status -eq 'healthy') { return $runtime }
        if ($runtime.status -eq 'conflict') { throw $runtime.detail }
        $whole = [int]$started.Elapsed.TotalSeconds
        if ($whole -ge $next) {
            Write-Host "[WAITING] $($config.Name) startup - $whole seconds of $timeoutSeconds" -ForegroundColor DarkYellow
            $next += 2
        }
        Start-Sleep -Milliseconds 500
    }
    throw "Startup timed out after $timeoutSeconds seconds. See $(Get-LogPath $config 'stderr') and $(Get-LogPath $config 'stdout')."
}

function Get-HarnessRetentionKey {
    Add-Type -AssemblyName System.Security
    $secretRoot = Join-Path $lifecycleRoot 'secrets'
    $secretPath = Join-Path $secretRoot 'harness-worker-retention.dpapi'
    if (-not (Test-Path -LiteralPath $secretRoot -PathType Container)) {
        New-Item -ItemType Directory -Force -Path $secretRoot | Out-Null
    }
    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    & icacls.exe $secretRoot /inheritance:r /grant:r "$($identity.Name):(OI)(CI)F" 'SYSTEM:(OI)(CI)F' | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'Could not restrict the HARNESS retention secret directory ACL.' }
    $entropy = [Text.Encoding]::UTF8.GetBytes('MissionControl:HARNESS-02B:WorkerRetention:v1')
    if (Test-Path -LiteralPath $secretPath -PathType Leaf) {
        $protected = [IO.File]::ReadAllBytes($secretPath)
        $bytes = [Security.Cryptography.ProtectedData]::Unprotect(
            $protected, $entropy, [Security.Cryptography.DataProtectionScope]::CurrentUser)
    } else {
        $bytes = New-Object byte[] 48
        $rng = [Security.Cryptography.RandomNumberGenerator]::Create()
        try { $rng.GetBytes($bytes) } finally { $rng.Dispose() }
        $protected = [Security.Cryptography.ProtectedData]::Protect(
            $bytes, $entropy, [Security.Cryptography.DataProtectionScope]::CurrentUser)
        [IO.File]::WriteAllBytes($secretPath, $protected)
    }
    & icacls.exe $secretPath /inheritance:r /grant:r "$($identity.Name):F" 'SYSTEM:F' | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'Could not restrict the HARNESS retention secret file ACL.' }
    if ($bytes.Length -lt 32) { throw 'Protected HARNESS retention key is invalid.' }
    return [Convert]::ToBase64String($bytes)
}

function Get-LaunchEnvironmentBlock($config) {
    $variables = [System.Collections.Hashtable]::new([StringComparer]::OrdinalIgnoreCase)
    foreach ($entry in [Environment]::GetEnvironmentVariables('Process').GetEnumerator()) {
        $variables[[string]$entry.Key] = [string]$entry.Value
    }
    if ($config.Name -in @('worker','mission')) {
        $variables['WORKER_HARNESS_RESULT_RETENTION_KEY'] = Get-HarnessRetentionKey
        $variables['WORKER_HARNESS_RESULT_RETENTION_DIR'] = Join-Path $lifecycleRoot 'harness-results'
        New-Item -ItemType Directory -Force -Path $variables['WORKER_HARNESS_RESULT_RETENTION_DIR'] | Out-Null
    }
    $lines = @($variables.Keys | Sort-Object | ForEach-Object { "$_=$($variables[$_])" })
    return (($lines -join "`0") + "`0`0")
}

function Start-Application($config) {
    $runtime = Get-Runtime $config
    if ($runtime.status -eq 'healthy') { Write-Host ('[ALREADY RUNNING] {0} PID {1}, port {2}.' -f $config.Name,$runtime.pid,$config.Port) -ForegroundColor Green; return 0 }
    if ($runtime.status -eq 'conflict') { Write-Host ('[CONFLICT] {0} Nothing was stopped.' -f $runtime.detail) -ForegroundColor Red; return 3 }
    if ($runtime.status -eq 'unhealthy' -or $runtime.status -eq 'starting') { Write-Host "[NOT READY] $($runtime.detail) Refusing duplicate startup." -ForegroundColor Red; return 7 }
    Write-Host "[$($config.Name.ToUpperInvariant()) - START] Port $($config.Port); repository $($config.Root)" -ForegroundColor Cyan
    $argString = ($config.Arguments | ForEach-Object { Quote-Argument ([string]$_) }) -join ' '
    $environmentBlock = Get-LaunchEnvironmentBlock $config
    $pidValue = [ApplicationLifecycle.NativeProcess]::Start($config.Executable,$argString,$config.Root,(Get-LogPath $config 'stdout'),(Get-LogPath $config 'stderr'),$environmentBlock)
    $environmentBlock = $null
    Start-Sleep -Milliseconds 150
    $processInfo = Get-ProcessInfo $pidValue
    if (-not $processInfo) { Write-Host '[START FAILED] Process exited before identity could be recorded.' -ForegroundColor Red; return 4 }
    $created = $processInfo.CreationDate.ToUniversalTime().ToString('o')
    $state = [ordered]@{ application=$config.Name; pid=$pidValue; process_start_utc=$created; port=$config.Port; executable=$config.Executable; arguments=$argString; repository=$config.Root; health_url=$config.HealthUrl; process_group_id=$pidValue; started_at_utc=[DateTime]::UtcNow.ToString('o') }
    $statePath = Get-StatePath $config
    $tmp = "$statePath.$PID.tmp"
    $state | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $tmp -Encoding UTF8
    Move-Item -LiteralPath $tmp -Destination $statePath -Force
    try {
        $ready = Wait-Ready $config 90
        Write-Host "[READY] $($config.Name) PID $($ready.pid), $($config.HealthUrl)." -ForegroundColor Green
        return 0
    } catch {
        Write-Host "[START INCOMPLETE] $($_.Exception.Message)" -ForegroundColor Red
        return 6
    }
}

function Stop-Application($config,[bool]$forceRequested) {
    $runtime = Get-Runtime $config
    if ($runtime.status -eq 'stopped') { Write-Host "[ALREADY STOPPED] $($config.Name)." -ForegroundColor Yellow; return 0 }
    if ($runtime.status -eq 'conflict') { Write-Host "[CONFLICT] $($runtime.detail) Refusing to stop the listener." -ForegroundColor Red; return 3 }
    $targetPid = if ($runtime.state -and $runtime.ownership -eq 'managed') { [int]$runtime.state.pid } else { [int]$runtime.pid }
    $targetInfo = Get-ProcessInfo $targetPid
    if (-not (Test-ProcessIdentity $config $targetInfo $runtime.state)) { Write-Host "[IDENTITY UNKNOWN] Refusing to stop PID $targetPid." -ForegroundColor Red; return 3 }
    Write-Host "[$($config.Name.ToUpperInvariant()) - STOP] PID $targetPid, port $($config.Port)." -ForegroundColor Cyan
    if ($forceRequested) {
        Write-Host '[FORCE] Terminating the verified application process tree by explicit request.' -ForegroundColor Yellow
        & taskkill.exe /PID $targetPid /T /F | Out-Host
    } elseif ($config.Name -eq 'mission') {
        try {
            $response = Invoke-WebRequest -UseBasicParsing -Method Post -Uri "http://127.0.0.1:$($config.Port)/api/shutdown" -ContentType 'application/json' -Body '{}' -TimeoutSec 5 -ErrorAction Stop
            if ($response.StatusCode -ne 202) { Write-Host "[GRACEFUL STOP FAILED] Expected HTTP 202; received $($response.StatusCode)." -ForegroundColor Red; return 5 }
            Write-Host '[STOPPING] Mission Control accepted the graceful Uvicorn shutdown request.' -ForegroundColor DarkYellow
        } catch {
            Write-Host "[GRACEFUL STOP FAILED] $($_.Exception.Message)" -ForegroundColor Red
            return 5
        }
    } else {
        $errorCode = 0
        $sent = [ApplicationLifecycle.NativeProcess]::BreakGroup($targetPid,[ref]$errorCode)
        if (-not $sent) {
            Write-Host ('[GRACEFUL STOP UNAVAILABLE] Windows could not address the process console group (error {0}). Use {1}.cmd stop -Force only if a verified force-stop is intended.' -f $errorCode,$name) -ForegroundColor Red
            return 5
        }
        Write-Host '[STOPPING] Graceful CTRL+BREAK sent to the verified process group.' -ForegroundColor DarkYellow
    }
    $timer = [Diagnostics.Stopwatch]::StartNew()
    $next = 0
    while ($timer.Elapsed.TotalSeconds -lt 30) {
        $proc = Get-ProcessInfo $targetPid
        $listener = Get-Listener $config.Port
        if (-not $proc -and -not $listener.Pid) {
            Remove-Item -LiteralPath (Get-StatePath $config) -Force -ErrorAction SilentlyContinue
            Write-Host "[STOPPED] PID exited and port $($config.Port) released after $([math]::Round($timer.Elapsed.TotalSeconds,1)) seconds." -ForegroundColor Green
            return 0
        }
        $whole = [int]$timer.Elapsed.TotalSeconds
        if ($whole -ge $next) { Write-Host "[WAITING] Shutdown in progress - $whole seconds." -ForegroundColor DarkYellow; $next += 2 }
        Start-Sleep -Milliseconds 500
    }
    Write-Host "[STOP TIMEOUT] PID/port remains after 30 seconds; no replacement was started." -ForegroundColor Red
    return 6
}

function Show-Status($config) {
    $runtime = Get-Runtime $config
    $result = [ordered]@{ application=$config.Name; status=$runtime.status; ownership=$runtime.ownership; host='127.0.0.1'; port=$config.Port; pid=$runtime.pid; process_started=$runtime.process.CreationDate; executable=$runtime.process.ExecutablePath; repository=$config.Root; health_url=$config.HealthUrl; health=$(if ($runtime.status -eq 'healthy') {'passed'} elseif ($runtime.status -eq 'unhealthy') {'failed'} else {'unknown'}); readiness=$(if ($runtime.status -eq 'healthy') {'ready'} elseif ($runtime.status -eq 'starting') {'starting'} else {'not_ready'}); detail=$runtime.detail }
    if ($Json) { Write-Output ($result | ConvertTo-Json -Depth 5); return }
    Write-Host "$($config.Name.ToUpperInvariant()) STATUS" -ForegroundColor Cyan
    Write-Host "Repository: $($config.Root)"
    Write-Host "Endpoint:   http://127.0.0.1:$($config.Port)"
    Write-Host "State:      $($runtime.status.ToUpperInvariant()) ($($runtime.ownership))"
    if ($runtime.pid) { Write-Host "PID:        $($runtime.pid)"; Write-Host "Executable: $($runtime.process.ExecutablePath)"; Write-Host "Started:    $($runtime.process.CreationDate)" }
    Write-Host "Health:     $($result.health)"
    Write-Host "Readiness:  $($result.readiness)"
    Write-Host "Detail:     $($runtime.detail)"
    if ($runtime.status -in @('healthy','unhealthy')) { Write-Host "URL:        http://127.0.0.1:$($config.Port)/" }
    if ($runtime.status -eq 'conflict') { return 3 }
    if ($runtime.status -eq 'unhealthy') { return 7 }
    if ($runtime.status -eq 'healthy') { return 0 }
    if ($runtime.status -eq 'starting') { return 2 }
    return 1
}

function Restart-Mission($config) {
    $before = Get-Runtime $config
    if ($before.status -ne 'healthy') { Write-Host "[RESTART ABORTED] Mission Control must be healthy and identified before its self-restart (state: $($before.status))." -ForegroundColor Red; return 3 }
    $oldPid = [int]$before.pid
    Write-Host "[MISSION - RESTART] Requesting the existing graceful restart endpoint on port $($config.Port)." -ForegroundColor Cyan
    try {
        $response = Invoke-WebRequest -UseBasicParsing -Method Post -Uri "http://127.0.0.1:$($config.Port)/api/restart" -ContentType 'application/json' -Body '{}' -TimeoutSec 5 -ErrorAction Stop
        if ($response.StatusCode -ne 202) { Write-Host "[RESTART FAILED] Expected HTTP 202, received $($response.StatusCode)." -ForegroundColor Red; return 4 }
    } catch { Write-Host "[RESTART FAILED] Could not request graceful restart: $($_.Exception.Message)" -ForegroundColor Red; return 4 }
    $timer = [Diagnostics.Stopwatch]::StartNew()
    $next = 0
    while ($timer.Elapsed.TotalSeconds -lt 60) {
        $after = Get-Runtime $config
        if ($after.status -eq 'healthy' -and [int]$after.pid -ne $oldPid) {
            $replacement = Get-ProcessInfo ([int]$after.pid)
            if (-not $replacement) { Write-Host '[RESTART FAILED] Replacement process identity disappeared before it could be recorded.' -ForegroundColor Red; return 5 }
            $created = $replacement.CreationDate.ToUniversalTime().ToString('o')
            $state = [ordered]@{
                application=$config.Name
                pid=[int]$after.pid
                process_start_utc=$created
                port=$config.Port
                executable=$config.Executable
                arguments=(($config.Arguments | ForEach-Object { Quote-Argument ([string]$_) }) -join ' ')
                repository=$config.Root
                health_url=$config.HealthUrl
                process_group_id=[int]$after.pid
                started_at_utc=[DateTime]::UtcNow.ToString('o')
            }
            $statePath = Get-StatePath $config
            $tmp = "$statePath.$PID.tmp"
            $state | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $tmp -Encoding UTF8
            Move-Item -LiteralPath $tmp -Destination $statePath -Force
            Write-Host "[READY] Mission Control restarted as PID $($after.pid); health passed in $([math]::Round($timer.Elapsed.TotalSeconds,1)) seconds." -ForegroundColor Green
            return 0
        }
        $whole = [int]$timer.Elapsed.TotalSeconds
        if ($whole -ge $next) { Write-Host "[WAITING] Mission Control restart - $whole seconds of 60; current state $($after.status)." -ForegroundColor DarkYellow; $next += 2 }
        Start-Sleep -Milliseconds 500
    }
    Write-Host '[RESTART TIMEOUT] No healthy replacement process was verified within 60 seconds.' -ForegroundColor Red
    return 6
}

if ($Action -eq 'help') {
    Write-Host "Usage: $name.cmd [start|stop|restart|status|help] [-Port <port>] [-Force] [--json]"
    Write-Host 'No argument starts the default service. start/stop/status are idempotent.'
    Write-Host 'stop -Force is available only for a positively identified process after graceful stop is unavailable.'
    switch ($name) {
        worker { Write-Host 'Existing command preserved: worker.cmd serve [Worker CLI options]. Other commands continue to the Worker CLI.' }
        writer { Write-Host 'Existing commands preserved: writer.cmd web|serve [options], writer.cmd <Writer CLI command>.' }
        workbench { Write-Host 'Existing foreground form preserved: workbench.cmd --port <port>.' }
        alive { Write-Host 'Existing foreground form preserved: alive.cmd --host <host> --port <port>.' }
        mission { Write-Host 'Existing options preserved: mission.cmd --port <port> [--rebuild] [--no-browser] and mission.cmd --dev.' }
    }
    exit 0
}

try { $config = Resolve-Config } catch { Write-Host "[INVALID CONFIGURATION] $($_.Exception.Message)" -ForegroundColor Red; exit 2 }
if ($Json -and $Action -ne 'status') { Write-Host '--json is only supported with status.'; exit 2 }

switch ($Action) {
    start { exit (Start-Application $config) }
    stop { exit (Stop-Application $config ([bool]$Force)) }
    status {
        if ($Json) { Show-Status $config | Write-Output; return }
        exit (Show-Status $config)
    }
    restart {
        if ($name -eq 'mission') { exit (Restart-Mission $config) }
        Write-Host "[$($name.ToUpperInvariant()) - RESTART] Port $($config.Port)." -ForegroundColor Cyan
        $stopResult = Stop-Application $config ([bool]$Force)
        if ($stopResult -ne 0) { Write-Host '[RESTART ABORTED] Existing process did not stop safely; no replacement started.' -ForegroundColor Red; exit $stopResult }
        Start-Sleep -Milliseconds 500
        $startResult = Start-Application $config
        if ($startResult -eq 0) { Write-Host ('[RESTARTED] {0} is ready.' -f $config.Name) -ForegroundColor Green }
        exit $startResult
    }
}


