param(
    [string]$TaskName = "F1 BI Pipeline Refresh",
    [string]$Schedule = "Daily",
    [string]$At = "08:00"
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$runner = Join-Path $root "scripts\run_pipeline.ps1"

$action = New-ScheduledTaskAction `
    -Execute "powershell.exe" `
    -Argument "-ExecutionPolicy Bypass -File `"$runner`" -Mode incremental"

switch ($Schedule) {
    "Daily" {
        $trigger = New-ScheduledTaskTrigger -Daily -At $At
    }
    "Hourly" {
        $start = [datetime]::Today.AddHours(1)
        $trigger = New-ScheduledTaskTrigger -Once -At $start `
            -RepetitionInterval (New-TimeSpan -Hours 1) `
            -RepetitionDuration ([TimeSpan]::MaxValue)
    }
    default {
        throw "Unsupported schedule: $Schedule"
    }
}

Register-ScheduledTask `
    -TaskName $TaskName `
    -Action $action `
    -Trigger $trigger `
    -Description "Runs the Automated F1 Data & BI Pipeline." `
    -Force
