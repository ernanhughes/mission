function Test-WorkbenchProcessIdentity {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)] [string]$Root,
        [Parameter(Mandatory)] [int]$Port,
        [Parameter(Mandatory)] $Listener,
        [Parameter(Mandatory)] [scriptblock]$ProcessLookup,
        [Parameter(Mandatory)] [scriptblock]$OwnerLookup,
        [ValidateRange(1,8)] [int]$MaxAncestorDepth = 4
    )

    $rootPath = [System.IO.Path]::GetFullPath($Root).TrimEnd('\')
    $pythonPath = Join-Path $rootPath '.venv\Scripts\python.exe'
    $currentOwner = [Security.Principal.WindowsIdentity]::GetCurrent().Name
    try { $listenerOwner = [string](& $OwnerLookup $Listener) } catch { return $false }
    if ($listenerOwner -eq '' -or $listenerOwner -ine $currentOwner) { return $false }
    $isExpectedPort = {
        param($process)
        $command = ([string]$process.CommandLine).Replace('/', '\')
        $matches = [regex]::Matches($command, '(?:^|\s)--port\s+(\d+)(?=\s|$)')
        if ($matches.Count -gt 1) { return $false }
        if ($matches.Count -eq 1) { return ([int]$matches[0].Groups[1].Value -eq $Port) }
        return ($Port -eq 7420)
    }
    $isWorkbenchModule = {
        param($process)
        $command = ([string]$process.CommandLine).Replace('/', '\')
        return ($command -match '(^|\s)-m\s+workbench(\s|$)')
    }
    $sameOwner = {
        param($left, $right)
        try {
            $leftOwner = [string](& $OwnerLookup $left)
            $rightOwner = [string](& $OwnerLookup $right)
            return ($leftOwner -ne '' -and $leftOwner -eq $rightOwner)
        } catch { return $false }
    }

    if (-not (& $isWorkbenchModule $Listener) -or -not (& $isExpectedPort $Listener)) {
        return $false
    }

    $listenerPath = [string]$Listener.ExecutablePath
    if ([string]::Equals($listenerPath, $pythonPath, [StringComparison]::OrdinalIgnoreCase)) {
        return $true
    }

    # Workbench's interactive entrypoint can start a listener child under a
    # different Python executable. Accept it only when its verified ancestor
    # is the repository venv launcher for the same module, port and user.
    $current = $Listener
    $visited = [System.Collections.Generic.HashSet[int]]::new()
    for ($depth = 0; $depth -lt $MaxAncestorDepth; $depth++) {
        $parentId = [int]$current.ParentProcessId
        if ($parentId -le 0 -or -not $visited.Add($parentId)) { return $false }
        $parent = & $ProcessLookup $parentId
        if (-not $parent) { return $false }
        $parentPath = [string]$parent.ExecutablePath
        $parentIsRepositoryPython = $parentPath.StartsWith(
            $pythonPath, [StringComparison]::OrdinalIgnoreCase)
        if ($parentIsRepositoryPython -and
            (& $isWorkbenchModule $parent) -and
            (& $isExpectedPort $parent) -and
            (& $sameOwner $Listener $parent)) {
            return $true
        }
        $current = $parent
    }
    return $false
}
