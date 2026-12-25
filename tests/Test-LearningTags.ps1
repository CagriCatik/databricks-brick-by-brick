#Requires -Version 7.0
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false

function Invoke-TestGit {
    param([string[]]$GitArgs)
    $out = & git @GitArgs
    if ($LASTEXITCODE -ne 0) { throw "Git failed: $($GitArgs -join ' ')" }
    $out
}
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

$fixture = Join-Path ([System.IO.Path]::GetTempPath()) "learning-tags-$([guid]::NewGuid())"
$repo = Join-Path $fixture 'repo'
$remote = Join-Path $fixture 'remote.git'
$source = Split-Path -Parent $PSScriptRoot
New-Item -ItemType Directory -Path $fixture, $repo | Out-Null
try {
    Invoke-TestGit @('init', '--bare', $remote) | Out-Null
    Invoke-TestGit @('-C', $repo, 'init', '-b', 'main') | Out-Null
    Invoke-TestGit @('-C', $repo, 'config', 'user.name', 'Learning Test') | Out-Null
    Invoke-TestGit @('-C', $repo, 'config', 'user.email', 'test@example.invalid') | Out-Null
    Invoke-TestGit @('-C', $repo, 'remote', 'add', 'origin', $remote) | Out-Null
    Copy-Item (Join-Path $source 'scripts') $repo -Recurse
    Copy-Item (Join-Path $source 'curriculum.json') $repo
    $manifestPath = Join-Path $repo 'curriculum.json'
    $manifest = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json
    $complete = Join-Path $repo 'scripts/Complete-Chapter.ps1'
    $progress = Join-Path $repo 'scripts/Get-LearningProgress.ps1'

    function Add-TestChapter {
        param([int]$Number)
        $dir = Join-Path $repo "learning/$($manifest.chapters[$Number - 1])"
        New-Item -ItemType Directory -Path $dir -Force | Out-Null
        Set-Content (Join-Path $dir 'README.md') "Chapter $Number"
    }
    function Commit-TestChanges {
        param([string]$Message)
        Invoke-TestGit @('-C', $repo, 'add', '.') | Out-Null
        Invoke-TestGit @('-C', $repo, 'commit', '-m', $Message) | Out-Null
        Invoke-TestGit @('-C', $repo, 'push', 'origin', 'main') | Out-Null
    }
    function Get-TestTag {
        param([int]$Number)
        "chapter/$($manifest.chapters[$Number - 1])"
    }
    function Get-TestRow {
        param($Report, [int]$Number)
        $Report.Chapters | Where-Object Number -eq $Number
    }

    Commit-TestChanges 'Commit curriculum without chapters'
    $empty = & $progress -AsObject
    Assert ($empty.Total -eq 32 -and $empty.Planned -eq 32 -and $empty.InProgress -eq 0) 'Manifest-only repository: all 32 planned'
    Assert-Rejected { & $complete -Chapter 1 -Confirm:$false } 'no committed directory'

    Add-TestChapter 1
    $untracked = & $progress -AsObject
    Assert ($untracked.Planned -eq 32) 'Untracked chapter does not change progress'
    Invoke-TestGit @('-C', $repo, 'add', '.') | Out-Null
    Assert ((& $progress -AsObject).Planned -eq 32) 'Staged but uncommitted chapter remains planned'
    Commit-TestChanges 'Start chapter 01'
    Invoke-TestGit @('-C', $repo, 'tag', '-a', 'v0.1.0', '-m', 'Initial learning baseline') | Out-Null
    Invoke-TestGit @('-C', $repo, 'push', 'origin', 'refs/tags/v0.1.0') | Out-Null
    $initial = & $progress -AsObject
    Assert ($initial.Total -eq 32 -and $initial.Completed -eq 0 -and $initial.Planned -eq 31 -and $initial.InProgress -eq 1 -and $initial.Invalid -eq 0) 'Real initial layout: 31 planned, 1 in progress; baseline is not completion'
    Assert ((Get-TestRow $initial 1).Path -eq 'learning/01-data-engineering-foundations') 'Exact curriculum path'
    Assert-Rejected { & $complete -Chapter 9 -Confirm:$false } 'no committed directory'

    & $complete -Chapter 1 -WhatIf
    Assert (@(Invoke-TestGit @('-C', $repo, 'tag', '--list', 'chapter/*')).Count -eq 0) 'WhatIf creates no chapter tags'

    Invoke-TestGit @('-C', $repo, 'switch', '-c', 'work') | Out-Null
    Assert-Rejected { & $complete -Chapter 1 -Confirm:$false } 'Switch to main'
    Invoke-TestGit @('-C', $repo, 'switch', 'main') | Out-Null
    Set-Content (Join-Path $repo 'dirty.txt') 'dirty'
    Assert-Rejected { & $complete -Chapter 1 -Confirm:$false } 'Working tree is dirty'
    Remove-Item (Join-Path $repo 'dirty.txt')
    Invoke-TestGit @('-C', $repo, 'commit', '--allow-empty', '-m', 'Practice step') | Out-Null
    Assert-Rejected { & $complete -Chapter 1 -Confirm:$false } 'match origin/main'
    Invoke-TestGit @('-C', $repo, 'push', 'origin', 'main') | Out-Null

    & $complete -Chapter 1 -Confirm:$false
    $after = & $progress -AsObject
    Assert ($after.Completed -eq 1 -and $after.Planned -eq 31 -and $after.InProgress -eq 0 -and $after.Percent -eq 3.13) 'Exactly one completed chapter; all others planned'
    $row = Get-TestRow $after 1
    Assert ($row.Status -eq 'Completed' -and $row.Commit -eq (Invoke-TestGit @('-C', $repo, 'rev-parse', 'HEAD'))) 'Remote tag points to exact HEAD'
    $tag = Get-TestTag 1
    Assert ((Invoke-TestGit @('-C', $repo, 'cat-file', '-t', "refs/tags/$tag")) -eq 'tag') 'Annotated tag'
    Assert-Rejected { & $complete -Chapter 1 -Confirm:$false } 'already has an annotated remote tag'

    # Chapters can be started out of order.
    foreach ($number in 9,10,11,12) { Add-TestChapter $number }
    Commit-TestChanges 'Start four additional chapters'
    $started = & $progress -AsObject
    Assert ($started.Completed -eq 1 -and $started.InProgress -eq 4 -and $started.Planned -eq 27) 'Incremental and out-of-order chapters'

    $tag = Get-TestTag 10
    Invoke-TestGit @('-C', $repo, 'tag', $tag) | Out-Null
    Invoke-TestGit @('-C', $repo, 'push', 'origin', "refs/tags/$tag") | Out-Null
    $invalid = & $progress -AsObject
    Assert ($invalid.Completed -eq 1 -and $invalid.Invalid -eq 1) 'Lightweight tag is not progress'
    Assert-Rejected { & $complete -Chapter 10 -Confirm:$false } 'not annotated'

    $tag = Get-TestTag 11
    Invoke-TestGit @('-C', $repo, 'tag', '-a', $tag, '-m', 'Retry fixture') | Out-Null
    Assert ((Get-TestRow (& $progress -AsObject) 11).Status -eq 'In progress') 'Unpublished local tag is ignored'
    & $complete -Chapter 11 -Confirm:$false
    Assert ((& $progress -AsObject).Completed -eq 2) 'Retry matching local-only tag'
    $tag = Get-TestTag 12
    Invoke-TestGit @('-C', $repo, 'tag', $tag) | Out-Null
    Assert-Rejected { & $complete -Chapter 12 -Confirm:$false } 'Conflicting local tag'

    # A tag for a nonexistent chapter must not inflate completion.
    $tag = Get-TestTag 32
    Invoke-TestGit @('-C', $repo, 'tag', '-a', $tag, '-m', 'Invalid fixture') | Out-Null
    Invoke-TestGit @('-C', $repo, 'push', 'origin', "refs/tags/$tag") | Out-Null
    $invalid = & $progress -AsObject
    Assert ($invalid.Completed -eq 2 -and $invalid.Invalid -eq 2 -and
        (Get-TestRow $invalid 32).Status -eq 'Invalid (missing chapter)') 'Remote tag without chapter is invalid'
    Assert ($invalid.Total -eq ($invalid.Completed + $invalid.Planned + $invalid.InProgress + $invalid.Invalid)) 'Statuses partition all chapters'

    # Uncommitted manifest changes must not affect reporting.
    $original = Get-Content -LiteralPath $manifestPath -Raw
    Set-Content -LiteralPath $manifestPath 'not-json'
    Assert ((& $progress -AsObject).Total -eq 32) 'Uses committed manifest rather than working copy'
    Invoke-TestGit @('-C', $repo, 'add', 'curriculum.json') | Out-Null
    Invoke-TestGit @('-C', $repo, 'commit', '-m', 'Invalid manifest fixture') | Out-Null
    Assert-Rejected { & $progress -AsObject } 'Invalid curriculum.json'
    Set-Content -LiteralPath $manifestPath $original
    Commit-TestChanges 'Restore manifest'

    $manifest.chapters[1] = $manifest.chapters[0]
    $manifest | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $manifestPath
    Commit-TestChanges 'Duplicate manifest fixture'
    Assert-Rejected { & $progress -AsObject } 'expected unique chapter 02'
    Set-Content -LiteralPath $manifestPath $original
    Commit-TestChanges 'Restore manifest again'

    $unknown = Join-Path $repo 'learning/09-wrong-name'
    New-Item -ItemType Directory -Path $unknown | Out-Null
    Set-Content (Join-Path $unknown 'README.md') 'Unexpected chapter'
    Commit-TestChanges 'Unknown chapter fixture'
    Assert-Rejected { & $progress -AsObject } 'Unknown committed chapter directory'
    Write-Host 'All integration tests passed.'
} finally {
    Remove-Item -LiteralPath $fixture -Recurse -Force
}
