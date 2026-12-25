#Requires -Version 7.0
[CmdletBinding()]
param([switch]$AsObject)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'LearningTags.psm1') -Force
$repo = Split-Path -Parent $PSScriptRoot

$catalog = @(Get-LearningChapterCatalog $repo)
Import-Module (Join-Path $PSScriptRoot 'LearningGitHub.psm1') -Force
$config = Get-LearningGitHubConfig $repo $catalog -Optional
$remoteTags = Get-LearningRemoteTags $repo
$rows = @(
    foreach ($entry in $catalog) {
        $ref = "refs/tags/$($entry.Tag)"
        $status = if ($entry.Present) { 'In progress' } else { 'Planned' }
        $commit = $null
        if ($remoteTags.ContainsKey($ref)) {
            if (-not $entry.Present) {
                $status = 'Invalid (missing chapter)'
            } elseif ($remoteTags.ContainsKey("$ref^{}")) {
                $status = 'Completed'
                $commit = $remoteTags["$ref^{}"]
            } else {
                $status = 'Invalid (lightweight)'
            }
        }
        $mapping = if ($null -ne $config) { $config.chapters | Where-Object { $_.name -ceq $entry.Name } }
        [pscustomobject]@{
            Number = $entry.Number
            Chapter = $entry.Name
            Path = $entry.Path
            Status = $status
            Tag = $entry.Tag
            Commit = $commit
            Issue = if ($null -ne $mapping) { $mapping.issue } else { $null }
            Milestone = if ($null -ne $mapping) { $mapping.milestone } else { $null }
        }
    }
)
$completed = @($rows | Where-Object Status -eq 'Completed').Count
$planned = @($rows | Where-Object Status -eq 'Planned').Count
$inProgress = @($rows | Where-Object Status -eq 'In progress').Count
$invalid = @($rows | Where-Object Status -like 'Invalid*').Count
$report = [pscustomobject]@{
    Total = $rows.Count
    Completed = $completed
    Planned = $planned
    InProgress = $inProgress
    Invalid = $invalid
    Percent = [math]::Round(100 * $completed / $rows.Count, 2, [MidpointRounding]::AwayFromZero)
    Chapters = $rows
}

if ($AsObject) { return $report }
$rows | Format-Table Number, Chapter, Status, Issue, Milestone -AutoSize
Write-Host ("Completed: {0}/{1} ({2}%) | In progress: {3} | Planned: {4} | Invalid: {5}" -f
    $report.Completed, $report.Total, $report.Percent, $report.InProgress, $report.Planned, $report.Invalid)
