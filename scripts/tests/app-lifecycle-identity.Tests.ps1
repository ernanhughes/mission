Describe 'Test-WorkbenchProcessIdentity' {
    BeforeAll {
        . (Join-Path $PSScriptRoot '..\app-lifecycle-identity.ps1')
        $script:WorkbenchRoot = 'C:\Projects\workbench'
        $script:OwnerName = [Security.Principal.WindowsIdentity]::GetCurrent().Name
    }
    BeforeEach {
        $parents = @{}
        $script:Parents = $parents
        $script:Lookup = { param($processId) $parents[[int]$processId] }.GetNewClosure()
        $script:Owner = { param($process) [string]$process.Owner }.GetNewClosure()
    }

    It 'accepts the exact repository interpreter with the implicit documented default port' {
        $listener = [pscustomobject]@{
            ProcessId = 7420; ParentProcessId = 0
            ExecutablePath = 'C:\Projects\workbench\.venv\Scripts\python.exe'
            CommandLine = '".\.venv\Scripts\python.exe" -m workbench --author-decisions'
            Owner = $script:OwnerName
        }
        Test-WorkbenchProcessIdentity -Root $script:WorkbenchRoot -Port 7420 `
            -Listener $listener -ProcessLookup $script:Lookup -OwnerLookup $script:Owner | Should Be $true
    }

    It 'accepts a verified listener child of the repository Workbench interpreter' {
        $parent = [pscustomobject]@{
            ProcessId = 37184; ParentProcessId = 100
            ExecutablePath = 'C:\Projects\workbench\.venv\Scripts\python.exe'
            CommandLine = '".\.venv\Scripts\python.exe" -m workbench --author-decisions'
            Owner = $script:OwnerName
        }
        $script:Parents[37184] = $parent
        $listener = [pscustomobject]@{
            ProcessId = 28556; ParentProcessId = 37184
            ExecutablePath = 'C:\Users\ernan\AppData\Local\Programs\Python\Python313\python.exe'
            CommandLine = '".\.venv\Scripts\python.exe" -m workbench --author-decisions'
            Owner = $script:OwnerName
        }
        Test-WorkbenchProcessIdentity -Root $script:WorkbenchRoot -Port 7420 `
            -Listener $listener -ProcessLookup $script:Lookup -OwnerLookup $script:Owner | Should Be $true
    }

    It 'accepts an explicit matching port' {
        $listener = [pscustomobject]@{
            ProcessId = 7421; ParentProcessId = 0
            ExecutablePath = 'C:\Projects\workbench\.venv\Scripts\python.exe'
            CommandLine = 'C:\Projects\workbench\.venv\Scripts\python.exe -m workbench --port 7421'
            Owner = $script:OwnerName
        }
        Test-WorkbenchProcessIdentity -Root $script:WorkbenchRoot -Port 7421 `
            -Listener $listener -ProcessLookup $script:Lookup -OwnerLookup $script:Owner | Should Be $true
    }

    It 'rejects an implicit port for a non-default configuration' {
        $listener = [pscustomobject]@{
            ProcessId = 7421; ParentProcessId = 0
            ExecutablePath = 'C:\Projects\workbench\.venv\Scripts\python.exe'
            CommandLine = 'C:\Projects\workbench\.venv\Scripts\python.exe -m workbench'
            Owner = $script:OwnerName
        }
        Test-WorkbenchProcessIdentity -Root $script:WorkbenchRoot -Port 7421 `
            -Listener $listener -ProcessLookup $script:Lookup -OwnerLookup $script:Owner | Should Be $false
    }

    It 'rejects an explicitly different port' {
        $listener = [pscustomobject]@{
            ProcessId = 7420; ParentProcessId = 0
            ExecutablePath = 'C:\Projects\workbench\.venv\Scripts\python.exe'
            CommandLine = 'C:\Projects\workbench\.venv\Scripts\python.exe -m workbench --port 8790'
            Owner = $script:OwnerName
        }
        Test-WorkbenchProcessIdentity -Root $script:WorkbenchRoot -Port 7420 `
            -Listener $listener -ProcessLookup $script:Lookup -OwnerLookup $script:Owner | Should Be $false
    }

    It 'rejects an unrelated Python listener without a verified repository parent' {
        $listener = [pscustomobject]@{
            ProcessId = 7420; ParentProcessId = 100
            ExecutablePath = 'C:\Users\ernan\AppData\Local\Programs\Python\Python313\python.exe'
            CommandLine = 'python.exe -m workbench'
            Owner = $script:OwnerName
        }
        Test-WorkbenchProcessIdentity -Root $script:WorkbenchRoot -Port 7420 `
            -Listener $listener -ProcessLookup $script:Lookup -OwnerLookup $script:Owner | Should Be $false
    }

    It 'rejects a Workbench process owned by a different user' {
        $listener = [pscustomobject]@{
            ProcessId = 7420; ParentProcessId = 0
            ExecutablePath = 'C:\Projects\workbench\.venv\Scripts\python.exe'
            CommandLine = 'C:\Projects\workbench\.venv\Scripts\python.exe -m workbench'
            Owner = 'OTHERDOMAIN\other-user'
        }
        Test-WorkbenchProcessIdentity -Root $script:WorkbenchRoot -Port 7420 `
            -Listener $listener -ProcessLookup $script:Lookup -OwnerLookup $script:Owner | Should Be $false
    }

    It 'rejects a matching command line with an unrelated parent executable' {
        $script:Parents[37184] = [pscustomobject]@{
            ProcessId = 37184; ParentProcessId = 100
            ExecutablePath = 'C:\Python313\python.exe'
            CommandLine = 'python.exe -m workbench'
            Owner = $script:OwnerName
        }
        $listener = [pscustomobject]@{
            ProcessId = 28556; ParentProcessId = 37184
            ExecutablePath = 'C:\Users\ernan\AppData\Local\Programs\Python\Python313\python.exe'
            CommandLine = '".\.venv\Scripts\python.exe" -m workbench'
            Owner = $script:OwnerName
        }
        Test-WorkbenchProcessIdentity -Root $script:WorkbenchRoot -Port 7420 `
            -Listener $listener -ProcessLookup $script:Lookup -OwnerLookup $script:Owner | Should Be $false
    }
}
