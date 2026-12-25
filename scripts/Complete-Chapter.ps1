#Requires -Version 7.0
[CmdletBinding(SupportsShouldProcess, ConfirmImpact = 'High')]
param(
    [Parameter(Mandatory)]
    [ValidateRange(1, 32)]
    [int]$Chapter,
    [switch]$SkipGitHubSync
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'LearningTags.psm1') -Force
$repo = Split-Path -Parent $PSScriptRoot

$head = Get-LearningSyncedHead $repo
$catalog = @(Get-LearningChapterCatalog $repo)
$entry = $catalog | Where-Object Number -eq $Chapter
if (-not $entry.Present) {
    throw "Chapter $Chapter is planned but has no committed directory at $($entry.Path). Commit and push its learning material first."
}
$tag = $entry.Tag
$ref = "refs/tags/$tag"
$remoteTags = Get-LearningRemoteTags $repo
if ($remoteTags.ContainsKey($ref)) {
    if (-not $remoteTags.ContainsKey("$ref^{}")) {
        throw "Remote tag $tag already exists but is not annotated. Resolve manually; no tags were changed."
    }
    throw "Chapter already has an annotated remote tag: $tag. Existing milestones are immutable."
}

# A failed push may have left a local tag. Retry only when it is annotated
# and points to the exact same synchronized commit.
$local = @(Invoke-LearningGit $repo @('tag', '--list', $tag))
if ($local.Count -gt 0) {
    $type = (Invoke-LearningGit $repo @('cat-file', '-t', $ref)).Trim()
    $target = (Invoke-LearningGit $repo @('rev-parse', "$ref^{commit}")).Trim()
    if ($type -ne 'tag' -or $target -ne $head) {
        throw "Conflicting local tag $tag. Inspect manually; no tags were changed."
    }
}

if (-not $PSCmdlet.ShouldProcess("$tag at $head", 'Record chapter completion and push annotated tag to origin')) {
    return
}

# Recheck before writing; never force-update a milestone.
if ((Get-LearningSyncedHead $repo) -ne $head) { throw 'HEAD changed during confirmation.' }
if ($local.Count -eq 0) {
    Invoke-LearningGit $repo @('tag', '-a', $tag, $head, '-m', "Completed chapter $($entry.Name)") | Out-Host
}
Invoke-LearningGit $repo @('push', 'origin', "${ref}:${ref}") | Out-Host

$verified = Get-LearningRemoteTags $repo
$localObject = (Invoke-LearningGit $repo @('rev-parse', $ref)).Trim()
if (-not $verified.ContainsKey($ref) -or -not $verified.ContainsKey("$ref^{}") -or
    $verified[$ref] -ne $localObject -or $verified["$ref^{}"] -ne $head) {
    throw 'Push could not be verified. Inspect remote and local tags before retrying.'
}
Write-Host "Recorded $tag at $head."

# A tag is an immutable learning milestone; a failed issue sync is recoverable separately.
if (-not $SkipGitHubSync) {
    $mapping = @(Invoke-LearningGit $repo @('ls-tree', '--name-only', 'HEAD', '--', 'github-learning.json'))
    if ($mapping.Count -gt 0) {
        try {
            & (Join-Path $PSScriptRoot 'Sync-LearningGitHub.ps1') -Chapter $Chapter -Confirm:$false
        } catch {
            throw "Tag $tag was published and verified, but GitHub sync failed. Do not recreate the tag. Run Sync-LearningGitHub.ps1 -Chapter $Chapter after resolving the error. $($_.Exception.Message)"
        }
    }
}
