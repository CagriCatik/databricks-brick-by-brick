Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false
Import-Module (Join-Path $PSScriptRoot 'LearningTags.psm1')

function Get-LearningGitHubConfig {
    param([string]$RepositoryRoot, [object[]]$Catalog, [switch]$Optional)
    $found = @(Invoke-LearningGit $RepositoryRoot @('ls-tree', '--name-only', 'HEAD', '--', 'github-learning.json'))
    if ($found.Count -eq 0) {
        if ($Optional) { return }
        throw 'Missing committed github-learning.json.'
    }
    $json = (Invoke-LearningGit $RepositoryRoot @('show', 'HEAD:github-learning.json')) -join "`n"
    $config = ConvertFrom-Json -InputObject $json -AsHashtable -ErrorAction Stop
    if ($config.schemaVersion -ne 1 -or $config.repository -cnotmatch '^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$' -or
        $config.chapters.Count -ne $Catalog.Count) { throw 'Invalid GitHub learning configuration.' }
    $numbers = [System.Collections.Generic.HashSet[int]]::new()
    foreach ($entry in $Catalog) {
        $matches = @($config.chapters | Where-Object { $_.name -ceq $entry.Name })
        if ($matches.Count -ne 1 -or $matches[0].issue -isnot [ValueType] -or $matches[0].issue -lt 1 -or
            $matches[0].milestone -isnot [ValueType] -or $matches[0].milestone -lt 1 -or
            -not $numbers.Add([int]$matches[0].issue)) {
            throw "Invalid or duplicate GitHub mapping for $($entry.Name)."
        }
    }
    return ,$config
}

function Assert-LearningGitHubOrigin {
    param([string]$RepositoryRoot, [string]$Repository)
    $origin = [string](Invoke-LearningGit $RepositoryRoot @('remote', 'get-url', 'origin'))
    $expected = [regex]::Escape($Repository)
    if ($origin -notmatch "^(https://github\.com/|git@github\.com:|ssh://git@github\.com/)$expected(?:\.git)?/?$") {
        throw 'origin does not match the configured GitHub repository. No issues changed.'
    }
}

function Get-LearningIssueSyncPlan {
    param([string]$RepositoryRoot, [object[]]$Catalog, $Config, $RemoteTags, [int]$Chapter = 0)
    foreach ($entry in $Catalog) {
        if ($Chapter -ne 0 -and $entry.Number -ne $Chapter) { continue }
        $ref = "refs/tags/$($entry.Tag)"
        if (-not $entry.Present -or -not $RemoteTags.ContainsKey("$ref^{}") -or -not $RemoteTags.ContainsKey($ref)) {
            if ($Chapter -ne 0) { throw "Chapter $Chapter has no verified annotated remote completion tag and committed directory." }
            continue
        }
        $target = $RemoteTags["$ref^{}"]
        # The peeled object must be a commit contained in main, with the chapter at that exact historical snapshot.
        $type = [string](Invoke-LearningGit $RepositoryRoot @('cat-file', '-t', $target))
        if ($type -ne 'commit') { throw "Tag $($entry.Tag) does not identify a commit." }
        Invoke-LearningGit $RepositoryRoot @('merge-base', '--is-ancestor', $target, 'HEAD') | Out-Null
        $directory = @(Invoke-LearningGit $RepositoryRoot @('ls-tree', '-d', '--name-only', $target, '--', $entry.Path))
        if ($directory -cnotcontains $entry.Path) { throw "Tag $($entry.Tag) does not contain its chapter directory." }
        $mapping = $Config.chapters | Where-Object { $_.name -ceq $entry.Name }
        [pscustomobject]@{
            Chapter = $entry.Number
            Name = $entry.Name
            Issue = [int]$mapping.issue
            Milestone = [int]$mapping.milestone
            Tag = $entry.Tag
            Commit = $target
        }
    }
}

function Invoke-LearningGitHubRequest {
    param([string]$Method, [string]$Endpoint)
    $arguments = @('api', '--hostname', 'github.com', '--method', $Method, $Endpoint)
    if ($Method -eq 'PATCH') { $arguments += @('-f', 'state=closed', '-f', 'state_reason=completed') }
    $output = & gh @arguments
    if ($LASTEXITCODE -ne 0) { throw "GitHub API $Method failed for $Endpoint (exit $LASTEXITCODE)." }
    ConvertFrom-Json -InputObject ($output -join "`n") -AsHashtable -ErrorAction Stop
}

function Assert-LearningIssueIdentity {
    param($Issue, $Item)
    $marker = "<!-- learning-chapter:$($Item.Name) -->"
    if ($Issue.number -ne $Item.Issue -or $Issue.Contains('pull_request') -or
        $null -eq $Issue.body -or -not ([string]$Issue.body).Contains($marker) -or
        $null -eq $Issue.milestone -or $Issue.milestone.number -ne $Item.Milestone) {
        throw "Issue #$($Item.Issue) identity or milestone mismatch. No issue changed."
    }
}

function Invoke-LearningIssueTransition {
    param([string]$Repository, $Item, [scriptblock]$Request, [scriptblock]$ShouldClose)
    $endpoint = "repos/$Repository/issues/$($Item.Issue)"
    $issue = & $Request 'GET' $endpoint
    Assert-LearningIssueIdentity $issue $Item
    if ($issue.state -eq 'closed') {
        if ($issue.state_reason -ne 'completed') { throw "Issue #$($Item.Issue) was closed for another reason; inspect manually." }
        return 'Already closed'
    }
    if ($issue.state -ne 'open') { throw "Unexpected state for issue #$($Item.Issue)." }
    if (-not (& $ShouldClose $Item)) { return 'Skipped' }
    $result = & $Request 'PATCH' $endpoint
    Assert-LearningIssueIdentity $result $Item
    if ($result.state -ne 'closed' -or $result.state_reason -ne 'completed') {
        throw "Could not verify completed closure of issue #$($Item.Issue)."
    }
    'Closed'
}

Export-ModuleMember -Function Get-LearningGitHubConfig, Assert-LearningGitHubOrigin, Get-LearningIssueSyncPlan, Invoke-LearningGitHubRequest, Invoke-LearningIssueTransition
