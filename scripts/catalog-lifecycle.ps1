#requires -Version 5.1
[CmdletBinding()]
param(
    [Parameter(Mandatory)] [ValidateSet('next','cocoder','work','improve','stephanie')] [string]$Application,
    [Parameter(Mandatory)] [ValidateSet('start','stop','restart','status','help')] [string]$Action
)
$ErrorActionPreference='Stop'
$base='http://127.0.0.1:8790/api/applications'
$id=$Application.ToLowerInvariant()

function Get-App { Invoke-RestMethod -UseBasicParsing -Uri "$base/$id" -TimeoutSec 5 -ErrorAction Stop }
function Get-Definition($app) { $app.launch_definitions | Where-Object { $_.enabled -and $_.launch_type -eq 'server' -and $_.is_primary } | Select-Object -First 1 }
function Test-ExternalIdentity($app,$definition) {
    if (-not $definition.expected_port) { return $false }
    $listener=Get-NetTCPConnection -LocalPort ([int]$definition.expected_port) -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1
    if (-not $listener) { return $false }
    $process=Get-CimInstance Win32_Process -Filter "ProcessId = $($listener.OwningProcess)" -ErrorAction SilentlyContinue
    if (-not $process) { return $false }
    $cmd=([string]$process.CommandLine).Replace('/','\')
    $repo=([string]$app.repository_path).TrimEnd('\')
    $matched=$false
    foreach($arg in $definition.arguments) { if ($arg) { $matched=$true; if ($cmd -notlike "*$arg*") { return $false } } }
    if ($matched) { return $true }
    return ($repo -and $cmd -like "*$repo*")
}
function Show-AppStatus {
    $app=Get-App
    $definition=Get-Definition $app
    $state=[string]$app.status.state
    $identity=Test-ExternalIdentity $app $definition
    $listener=if($definition.expected_port){Get-NetTCPConnection -LocalPort ([int]$definition.expected_port) -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1}else{$null}
    $port=if($definition.expected_port){$definition.expected_port}else{'n/a'}
    Write-Host "$($app.name.ToUpperInvariant()) STATUS"
    Write-Host "Endpoint:   $($definition.browser_url)"
    Write-Host "Port:       $port"
    Write-Host "State:      $state ($($app.status.ownership))"
    Write-Host "Health:     $($app.status.health_state)"
    Write-Host "Detail:     $($app.status.detail)"
    if ($listener -and -not $identity) { Write-Host '[CONFLICT] Listener does not match the catalogued service identity.' -ForegroundColor Red; return 3 }
    if (-not $listener) { Write-Host '[NOT LISTENING] No process owns the configured service port.' -ForegroundColor Yellow; return 1 }
    if ($state -eq 'running' -and $app.status.health_state -eq 'healthy' -and $identity) { return 0 }
    if ($state -in @('stopped','unavailable')) { return 1 }
    return 7
}
function Wait-AppReady([string]$oldPid='') {
    $watch=[Diagnostics.Stopwatch]::StartNew(); $next=0; $nextHealthCheck=0
    while($watch.Elapsed.TotalSeconds -lt 90) {
        if($watch.Elapsed.TotalSeconds -ge $nextHealthCheck) {
            try{$null=Invoke-RestMethod -UseBasicParsing -Method Post -Uri "$base/$id/check-health" -TimeoutSec 5 -ErrorAction Stop}catch{}
            $nextHealthCheck=[int]$watch.Elapsed.TotalSeconds+2
        }
        $app=Get-App
        if ($app.status.state -eq 'running' -and $app.status.health_state -eq 'healthy' -and $app.status.ownership -eq 'managed' -and [string]$app.status.process_id -ne [string]$oldPid) {
            Write-Host "[READY] $($app.name) managed process $($app.status.process_id) is healthy at $($app.launch_definitions[0].browser_url)." -ForegroundColor Green
            return 0
        }
        $seconds=[int]$watch.Elapsed.TotalSeconds
        if($seconds -ge $next){Write-Host "[WAITING] $($app.name) readiness - $seconds seconds of 90; $($app.status.state)/$($app.status.health_state)." -ForegroundColor DarkYellow;$next+=2}
        Start-Sleep -Milliseconds 500
    }
    Write-Host '[TIMEOUT] Mission Control did not report a healthy managed replacement within 90 seconds.' -ForegroundColor Red
    return 6
}

if($Action -eq 'help') { Write-Host "Usage: $id.cmd [start|stop|restart|status|help]`nUses Mission Control's existing application catalogue/process manager at $base."; exit 0 }
try { $app=Get-App; $definition=Get-Definition $app } catch { Write-Host "[MISSION CONTROL UNAVAILABLE] $($_.Exception.Message)" -ForegroundColor Red; exit 4 }
if(-not $definition){Write-Host "[NO SERVER DEFINITION] No enabled primary server launch is configured for $id." -ForegroundColor Red;exit 2}
if($Action -eq 'status'){exit (Show-AppStatus)}

switch($Action){
    start {
        $code=Show-AppStatus
        if($code -eq 0){Write-Host "[ALREADY RUNNING] $($app.name) is healthy." -ForegroundColor Green;exit 0}
        if($code -eq 3){Write-Host '[START REFUSED] Resolve the unrelated or mismatched port owner first.' -ForegroundColor Red;exit 3}
        if($code -ne 1){Write-Host "[START REFUSED] Current state is not confirmed stopped (status code $code)." -ForegroundColor Red;exit $code}
        try{$body=@{launch_id=$definition.id;confirm=$false}|ConvertTo-Json;$null=Invoke-RestMethod -UseBasicParsing -Method Post -Uri "$base/$id/launch" -ContentType 'application/json' -Body $body -TimeoutSec 15 -ErrorAction Stop}catch{Write-Host "[START FAILED] $($_.Exception.Message)" -ForegroundColor Red;exit 5}
        exit (Wait-AppReady)
    }
    stop {
        $listener=Get-NetTCPConnection -LocalPort ([int]$definition.expected_port) -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1
        if($app.status.state -in @('stopped','unavailable','launch_failed') -and -not $listener){Write-Host "[ALREADY STOPPED] $($app.name); no listener is present." -ForegroundColor Yellow;exit 0}
        if($app.status.ownership -ne 'managed' -or -not $app.actions.stop.enabled){Write-Host '[STOP REFUSED] Mission Control does not own this process; no external listener was stopped.' -ForegroundColor Red;exit 3}
        try{$null=Invoke-RestMethod -UseBasicParsing -Method Post -Uri "$base/$id/stop" -TimeoutSec 15 -ErrorAction Stop}catch{Write-Host "[STOP FAILED] $($_.Exception.Message)" -ForegroundColor Red;exit 5}
        $watch=[Diagnostics.Stopwatch]::StartNew();while($watch.Elapsed.TotalSeconds -lt 30){$app=Get-App;$listener=Get-NetTCPConnection -LocalPort ([int]$definition.expected_port) -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1;$managed=$app.status.ownership -eq 'managed' -and [string]$app.status.process_id -ne '';if($app.status.state -eq 'stopped' -or (-not $listener -and -not $managed)){Write-Host "[STOPPED] $($app.name) has no managed process or listener after $([math]::Round($watch.Elapsed.TotalSeconds,1)) seconds." -ForegroundColor Green;exit 0};Write-Host "[WAITING] $($app.name) shutdown - $([int]$watch.Elapsed.TotalSeconds) seconds of 30." -ForegroundColor DarkYellow;Start-Sleep -Seconds 2}
        Write-Host '[STOP TIMEOUT] Mission Control still reports a running process.' -ForegroundColor Red;exit 6
    }
    restart {
        if($app.status.state -ne 'running' -or $app.status.ownership -ne 'managed' -or -not $app.actions.restart.enabled){Write-Host '[RESTART REFUSED] Restart requires a healthy Mission Control-managed process.' -ForegroundColor Red;exit 3}
        $oldPid=[string]$app.status.process_id
        try{$body=@{launch_id=$definition.id;confirm=$false}|ConvertTo-Json;$null=Invoke-RestMethod -UseBasicParsing -Method Post -Uri "$base/$id/restart" -ContentType 'application/json' -Body $body -TimeoutSec 15 -ErrorAction Stop}catch{Write-Host "[RESTART FAILED] $($_.Exception.Message)" -ForegroundColor Red;exit 5}
        exit (Wait-AppReady $oldPid)
    }
}
