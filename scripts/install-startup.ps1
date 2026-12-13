# Makes JCentic Hub start by itself when you sign in to Windows.
$ErrorActionPreference = 'Stop'

$name = 'JCentic Hub'
$backend = Join-Path (Split-Path -Parent $PSScriptRoot) 'backend'
$python = Join-Path $backend '.venv\Scripts\pythonw.exe'
$screens = Join-Path (Split-Path -Parent $backend) 'frontend\dist\index.html'

if (-not (Test-Path $python)) { throw "Run 'uv sync' in backend first." }
if (-not (Test-Path $screens)) { throw "Run 'npm run build' in frontend first." }

$user = "$env:USERDOMAIN\$env:USERNAME"
$action = New-ScheduledTaskAction -Execute $python -Argument '-m app.start' -WorkingDirectory $backend
$trigger = New-ScheduledTaskTrigger -AtLogOn -User $user
# Runs as you, in your session, so reminders can pop up.
$principal = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Limited
# No time limit: Windows would otherwise stop it after three days.
$settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit ([TimeSpan]::Zero) `
    -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -MultipleInstances IgnoreNew

Register-ScheduledTask -TaskName $name -Action $action -Trigger $trigger `
    -Principal $principal -Settings $settings -Force | Out-Null
Start-ScheduledTask -TaskName $name

Write-Host "$name starts with Windows. Open http://localhost:8000"
