param(
    [ValidateSet("init", "incremental", "backfill")]
    [string]$Mode = "incremental",
    [int]$StartSeason,
    [int]$EndSeason,
    [string]$PredictionsPath
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

if (Test-Path ".venv\Scripts\python.exe") {
    $python = ".venv\Scripts\python.exe"
} else {
    $python = "python"
}

$args = @("-m", "f1_bi_pipeline.cli", "--mode", $Mode)

if ($PSBoundParameters.ContainsKey("StartSeason")) {
    $args += @("--start-season", $StartSeason)
}
if ($PSBoundParameters.ContainsKey("EndSeason")) {
    $args += @("--end-season", $EndSeason)
}
if ($PSBoundParameters.ContainsKey("PredictionsPath")) {
    $args += @("--predictions-path", $PredictionsPath)
}

& $python @args
