# Stops JCentic Hub and no longer starts it with Windows. Your data stays.
$ErrorActionPreference = 'Stop'

$name = 'JCentic Hub'
Stop-ScheduledTask -TaskName $name
Unregister-ScheduledTask -TaskName $name -Confirm:$false

Write-Host "$name no longer starts with Windows."
