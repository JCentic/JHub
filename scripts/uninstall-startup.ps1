# Stops JCentic Hub and no longer starts it with Windows. Your data stays.
$ErrorActionPreference = 'Stop'

$name = 'JCentic Hub'
foreach ($task in $name, "$name window") {
    if (Get-ScheduledTask -TaskName $task -ErrorAction SilentlyContinue) {
        Stop-ScheduledTask -TaskName $task
        Unregister-ScheduledTask -TaskName $task -Confirm:$false
    }
}

Write-Host "$name no longer starts with Windows."
