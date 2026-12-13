# Brings your everyday JCentic Hub up to date with main.
$ErrorActionPreference = 'Stop'

$name = 'JCentic Hub'
$port = 8000
$project = Split-Path -Parent $PSScriptRoot

# A program that fails does not stop a script by itself.
function Invoke-Step([string] $What, [scriptblock] $Command) {
    Write-Host "`n== $What"
    & $Command
    if ($LASTEXITCODE -ne 0) { throw "$What failed. See the message above." }
}

Set-Location $project
if (git status --porcelain) {
    throw 'You have changes that are not committed. Commit them first, so they are not built into your everyday app.'
}

$before = git rev-parse main
Invoke-Step 'Switch to main' { git switch main }
Invoke-Step 'Download the latest main' { git pull --ff-only }
git diff --quiet $before HEAD -- frontend/package-lock.json
$newPackages = $LASTEXITCODE -ne 0

$installed = Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue
if ($installed) {
    Write-Host "`n== Stop $name"
    Stop-ScheduledTask -TaskName $name
    Start-Sleep -Seconds 2
    # In case Windows left the server itself running.
    Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue | ForEach-Object {
        $owner = Get-CimInstance Win32_Process -Filter "ProcessId = $($_.OwningProcess)"
        if ($owner.CommandLine -like '*app.start*') { Stop-Process -Id $owner.ProcessId -Force }
    }
}

try {
    Set-Location (Join-Path $project 'backend')
    Invoke-Step 'Update Python packages' { uv sync }

    Set-Location (Join-Path $project 'frontend')
    if ($newPackages) { Invoke-Step 'Update screen packages' { npm ci } }
    Invoke-Step 'Build the screens' { npm run build }
}
finally {
    Set-Location $project
    # Started again even after a failure, so you are not left without it.
    if ($installed) { Start-ScheduledTask -TaskName $name }
}

if (-not $installed) {
    Write-Host "`nUpdated. Run .\scripts\install-startup.ps1 to start it with Windows."
    return
}

Write-Host "`n== Check that it is running"
foreach ($try in 1..30) {
    Start-Sleep -Seconds 1
    try {
        Invoke-RestMethod "http://127.0.0.1:$port/api/health" | Out-Null
        Write-Host "$name is updated and running. Close its window and open it again."
        return
    }
    catch { }
}
throw "$name did not start. Look at $env:LOCALAPPDATA\JHub\jhub.log"
