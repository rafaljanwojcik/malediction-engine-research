# link.ps1: make this repo's scripts and data visible inside an engine checkout, where the study scripts expect them.
# Creates directory junctions; run again after moving either repo.
param([Parameter(Mandatory = $true)][string]$Engine)

$here = Split-Path -Parent $MyInvocation.MyCommand.Path
if (-not (Test-Path (Join-Path $Engine "scripts\bot_match.py"))) { throw "Not an engine checkout: $Engine" }

foreach ($rel in @("scripts\policy", "data\play_tests", "data\policy_testset")) {
    $dst = Join-Path $Engine $rel
    if (Test-Path $dst) {
        $item = Get-Item $dst -Force
        if ($item.LinkType -ne "Junction") { throw "$dst exists and is not a link; move it away first" }
        Write-Output "junction already there: $dst"
        continue
    }
    New-Item -ItemType Junction -Path $dst -Target (Join-Path $here $rel) | Out-Null
    Write-Output "junction: $dst"
}
