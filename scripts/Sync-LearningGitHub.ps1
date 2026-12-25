#Requires -Version 7.0
[CmdletBinding(SupportsShouldProcess, ConfirmImpact = 'High')]
param([ValidateRange(0,32)][int]$Chapter = 0)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'LearningTags.psm1') -Force
Import-Module (Join-Path $PSScriptRoot 'LearningGitHub.psm1') -Force
$repo = Split-Path -Parent $PSScriptRoot
$head = Get-LearningSyncedHead $repo
$catalog = @(Get-LearningChapterCatalog $repo)
$config = Get-LearningGitHubConfig $repo $catalog
Assert-LearningGitHubOrigin $repo $config.repository
$remoteTags = Get-LearningRemoteTags $repo
$plan = @(Get-LearningIssueSyncPlan $repo $catalog $config $remoteTags $Chapter)
if ($plan.Count -eq 0) { Write-Host 'No completed chapters to synchronize.'; return }
if (-not (Get-Command gh -CommandType Application -ErrorAction SilentlyContinue)) {
    throw 'Install GitHub CLI and authenticate (gh auth login --hostname github.com).'
}
$PSNativeCommandUseErrorActionPreference = $false
& gh auth status --hostname github.com
if ($LASTEXITCODE -ne 0) { throw 'GitHub CLI authentication required.' }

foreach ($item in $plan) {
    if ((Get-LearningSyncedHead $repo) -ne $head) { throw 'HEAD changed during synchronization.' }
    $latest = Get-LearningRemoteTags $repo
    $ref = "refs/tags/$($item.Tag)"
    if (-not $latest.ContainsKey($ref) -or -not $latest.ContainsKey("$ref^{}") -or
        $latest[$ref] -ne $remoteTags[$ref] -or $latest["$ref^{}"] -ne $item.Commit) {
        throw "Remote tag changed during synchronization: $($item.Tag)"
    }
    $approved = $PSCmdlet.ShouldProcess("$($config.repository)#$($item.Issue)", "Close issue after verified tag $($item.Tag)")
    $request = { param($method,$endpoint) Invoke-LearningGitHubRequest $method $endpoint }
    $decision = { param($candidate) $approved }.GetNewClosure()
    $state = Invoke-LearningIssueTransition $config.repository $item $request $decision
    Write-Host "#$($item.Issue) $($item.Name): $state"
}
