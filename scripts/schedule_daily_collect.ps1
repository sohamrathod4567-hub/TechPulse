<#
Collect jobs automatically every day with Windows Task Scheduler.

  powershell -ExecutionPolicy Bypass -File scripts\schedule_daily_collect.ps1               # daily at 09:00
  powershell -ExecutionPolicy Bypass -File scripts\schedule_daily_collect.ps1 -Time 18:30   # another time
  powershell -ExecutionPolicy Bypass -File scripts\schedule_daily_collect.ps1 -Remove       # stop it

If the computer is off or asleep at that time, the run starts soon after it is back on.
It runs only while you are signed in to Windows. Results: data\logs\daily_collect.log
#>
param(
    [string]$Time = '09:00',
    [switch]$Remove
)
$ErrorActionPreference = 'Stop'
$taskName = 'TechPulse Daily Job Collection'

if ($Remove) {
    Unregister-ScheduledTask -TaskName $taskName -Confirm:$false
    "Removed '$taskName'."
    exit
}

$root = Split-Path -Parent $PSScriptRoot
$python = Join-Path $root '.venv\Scripts\pythonw.exe'   # pythonw: no console window
$script = Join-Path $root 'src\techpulse\etl\daily_collect.py'
foreach ($path in $python, $script) {
    if (-not (Test-Path $path)) { throw "Not found: $path" }
}

$action = New-ScheduledTaskAction -Execute $python -Argument "`"$script`"" -WorkingDirectory $root
$trigger = New-ScheduledTaskTrigger -Daily -At $Time
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -RunOnlyIfNetworkAvailable `
    -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
    -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Hours 1)

Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings `
    -Description 'Collects new job postings into the TechPulse database.' -Force | Out-Null
$next = (Get-ScheduledTaskInfo -TaskName $taskName).NextRunTime
"Scheduled '$taskName' daily at $Time. Next run: $next"
