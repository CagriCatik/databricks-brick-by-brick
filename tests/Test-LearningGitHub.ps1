#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Import-Module (Join-Path $root 'scripts/LearningTags.psm1') -Force
Import-Module (Join-Path $root 'scripts/LearningGitHub.psm1') -Force

function Assert {
    param([bool]$Condition, [string]$Message)
    if (-not $Condition) { throw "FAIL: $Message" }
    Write-Host "PASS: $Message"
}
function Assert-Rejected {
    param([scriptblock]$Action, [string]$Pattern)
    $caught = $null
    try { & $Action | Out-Null } catch { $caught = $_ }
    Assert ($null -ne $caught -and $caught.Exception.Message -match $Pattern) "Rejected: $Pattern"
}

$fixture = Join-Path ([System.IO.Path]::GetTempPath()) "github-sync-$([guid]::NewGuid())"
$repo = Join-Path $fixture 'repo'
$remote = Join-Path $fixture 'remote.git'
New-Item -ItemType Directory -Path $fixture,$repo | Out-Null
try {
    Invoke-LearningGit $fixture @('init','--bare',$remote) | Out-Null
    Invoke-LearningGit $repo @('init','-b','main') | Out-Null
    Invoke-LearningGit $repo @('config','user.name','Learning Test') | Out-Null
    Invoke-LearningGit $repo @('config','user.email','test@example.invalid') | Out-Null
    Invoke-LearningGit $repo @('remote','add','origin',$remote) | Out-Null
    Copy-Item (Join-Path $root 'curriculum.json') $repo
    Copy-Item (Join-Path $root 'github-learning.json') $repo
    Invoke-LearningGit $repo @('add','.') | Out-Null
    Invoke-LearningGit $repo @('commit','-m','Manifest') | Out-Null
    $baseline = [string](Invoke-LearningGit $repo @('rev-parse','HEAD'))
    $dir = Join-Path $repo 'learning/01-data-engineering-foundations'
    New-Item -ItemType Directory -Path $dir -Force | Out-Null
    Set-Content (Join-Path $dir 'README.md') 'Test material'
    Invoke-LearningGit $repo @('add','.') | Out-Null
    Invoke-LearningGit $repo @('commit','-m','Start first chapter') | Out-Null
    Invoke-LearningGit $repo @('push','-u','origin','main') | Out-Null
    $catalog = @(Get-LearningChapterCatalog $repo)
    $config = Get-LearningGitHubConfig $repo $catalog
    Assert ($config.chapters.Count -eq 32) 'All 32 issue mappings'
    Assert-Rejected { Assert-LearningGitHubOrigin $repo $config.repository } 'origin does not match'
    $tags = Get-LearningRemoteTags $repo
    Assert (@(Get-LearningIssueSyncPlan $repo $catalog $config $tags).Count -eq 0) 'No tags means no writes planned'
    Assert-Rejected { Get-LearningIssueSyncPlan $repo $catalog $config $tags 1 } 'no verified annotated'
    $entry = $catalog | Where-Object Number -eq 1
    $ref = "refs/tags/$($entry.Tag)"
    Invoke-LearningGit $repo @('tag','-a',$entry.Tag,$baseline,'-m','Premature test tag') | Out-Null
    Invoke-LearningGit $repo @('push','origin',"${ref}:${ref}") | Out-Null
    $tags = Get-LearningRemoteTags $repo
    Assert-Rejected { Get-LearningIssueSyncPlan $repo $catalog $config $tags 1 } 'does not contain its chapter directory'
    # Fixture-only replacement, never used on the real GitHub repository.
    Invoke-LearningGit $repo @('tag','-f','-a',$entry.Tag,'HEAD','-m','Valid test tag') | Out-Null
    Invoke-LearningGit $repo @('push','--force','origin',"${ref}:${ref}") | Out-Null
    $tags = Get-LearningRemoteTags $repo
    $plan = @(Get-LearningIssueSyncPlan $repo $catalog $config $tags)
    Assert ($plan.Count -eq 1 -and $plan[0].Chapter -eq 1) 'Only verified chapter is eligible'
    $item = $plan[0]
    $state = @{ writes = 0; issue = @{
        number = $item.Issue
        body = "<!-- learning-chapter:$($item.Name) -->"
        milestone = @{number = $item.Milestone}
        state = 'open'
        state_reason = $null
    }}
    $request = {
        param($method,$endpoint)
        if ($method -eq 'PATCH') {
            $state.writes++
            $state.issue.state = 'closed'
            $state.issue.state_reason = 'completed'
        }
        $state.issue
    }.GetNewClosure()
    $allow = { param($candidate) $true }
    $deny = { param($candidate) $false }
    Assert ((Invoke-LearningIssueTransition $config.repository $item $request $deny) -eq 'Skipped' -and $state.writes -eq 0) 'Dry run makes no writes'
    $state.issue.body = 'Wrong issue'
    Assert-Rejected { Invoke-LearningIssueTransition $config.repository $item $request $allow } 'identity or milestone mismatch'
    Assert ($state.writes -eq 0) 'Wrong issue is not closed'
    $state.issue.body = "<!-- learning-chapter:$($item.Name) -->"
    $state.issue.milestone.number = 99999
    Assert-Rejected { Invoke-LearningIssueTransition $config.repository $item $request $allow } 'identity or milestone mismatch'
    Assert ($state.writes -eq 0) 'Wrong milestone is not closed'
    $state.issue.milestone.number = $item.Milestone
    Assert ((Invoke-LearningIssueTransition $config.repository $item $request $allow) -eq 'Closed' -and $state.writes -eq 1) 'Verified issue closed once'
    Assert ((Invoke-LearningIssueTransition $config.repository $item $request $allow) -eq 'Already closed' -and $state.writes -eq 1) 'Repeated synchronization is idempotent'
    $state.issue.state_reason = 'not_planned'
    Assert-Rejected { Invoke-LearningIssueTransition $config.repository $item $request $allow } 'closed for another reason'
    Write-Host 'All GitHub synchronization tests passed (isolated Git + mock GitHub API).'
} finally {
    Remove-Item -LiteralPath $fixture -Recurse -Force
}
