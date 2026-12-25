Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false

function Invoke-LearningGit {
    param([string]$RepositoryRoot, [string[]]$Arguments)
    $output = & git -C $RepositoryRoot @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "git $($Arguments -join ' ') failed (exit $LASTEXITCODE)."
    }
    $output
}

function Get-LearningChapterCatalog {
    param([string]$RepositoryRoot)
    $root = (Invoke-LearningGit $RepositoryRoot @('rev-parse', '--show-toplevel')).Trim()
    # Read the committed manifest, never untracked or staged-only changes.
    $json = (Invoke-LearningGit $root @('show', 'HEAD:curriculum.json')) -join "`n"
    try {
        $manifest = ConvertFrom-Json -InputObject $json -AsHashtable -ErrorAction Stop
    } catch {
        throw "Invalid curriculum.json in HEAD: $($_.Exception.Message)"
    }
    if ($manifest -isnot [System.Collections.IDictionary] -or
        -not $manifest.Contains('schemaVersion') -or $manifest.schemaVersion -ne 1 -or
        -not $manifest.Contains('chapterRoot') -or $manifest.chapterRoot -cne 'learning' -or
        -not $manifest.Contains('chapters') -or $manifest.chapters -isnot [array] -or
        $manifest.chapters.Count -ne 32) {
        throw 'Invalid curriculum.json: expected schemaVersion 1, chapterRoot learning, and 32 chapter names.'
    }
    $names = [System.Collections.Generic.HashSet[string]]::new([StringComparer]::Ordinal)
    for ($i = 0; $i -lt 32; $i++) {
        $name = $manifest.chapters[$i]
        $prefix = '{0:00}' -f ($i + 1)
        if ($name -isnot [string] -or $name -cnotmatch "^$prefix-[a-z0-9]+(?:-[a-z0-9]+)*$" -or
            -not $names.Add($name)) {
            throw "Invalid curriculum.json: expected unique chapter $prefix in numeric order."
        }
    }

    $directories = @()
    $rootEntries = @(Invoke-LearningGit $root @('ls-tree', '--name-only', 'HEAD', '--', 'learning'))
    if ($rootEntries -ccontains 'learning') {
        $trees = @(Invoke-LearningGit $root @('ls-tree', '-d', '--name-only', 'HEAD', '--', 'learning'))
        if ($trees -cnotcontains 'learning') { throw 'Committed learning path is not a directory.' }
        $directories = @(Invoke-LearningGit $root @('ls-tree', '-d', '--name-only', 'HEAD:learning'))
    }
    foreach ($directory in $directories) {
        if ($directory -match '^[0-9]+-' -and -not $names.Contains($directory)) {
            throw "Unknown committed chapter directory: learning/$directory. Check curriculum.json."
        }
    }
    for ($i = 0; $i -lt 32; $i++) {
        $name = $manifest.chapters[$i]
        [pscustomobject]@{
            Number = $i + 1
            Name = $name
            Path = "learning/$name"
            Tag = "chapter/$name"
            Present = $directories -ccontains $name
        }
    }
}

function Get-LearningRemoteTags {
    param([string]$RepositoryRoot)
    $tags = [System.Collections.Generic.Dictionary[string,string]]::new([StringComparer]::Ordinal)
    foreach ($line in @(Invoke-LearningGit $RepositoryRoot @('ls-remote', '--tags', 'origin'))) {
        $parts = $line -split "`t", 2
        if ($parts.Count -ne 2 -or $parts[0] -notmatch '^[0-9a-f]{40,64}$') {
            throw "Unexpected git ls-remote output: $line"
        }
        $tags.Add($parts[1], $parts[0])
    }
    # Keep the dictionary intact, including when it is empty.
    return ,$tags
}

function Get-LearningSyncedHead {
    param([string]$RepositoryRoot)
    $branch = [string](Invoke-LearningGit $RepositoryRoot @('branch', '--show-current'))
    if ($branch -cne 'main') { throw 'Switch to main before recording a chapter completion.' }
    $changes = @(Invoke-LearningGit $RepositoryRoot @('status', '--porcelain', '--untracked-files=all'))
    if ($changes.Count -gt 0) { throw 'Working tree is dirty. Commit or resolve changes first.' }
    $head = (Invoke-LearningGit $RepositoryRoot @('rev-parse', 'HEAD')).Trim()
    $remote = @(Invoke-LearningGit $RepositoryRoot @('ls-remote', '--heads', 'origin', 'refs/heads/main'))
    if ($remote.Count -ne 1 -or ($remote[0] -split "`t", 2)[0] -ne $head) {
        throw 'Local main must match origin/main exactly. Push or fast-forward before tagging.'
    }
    $head
}

Export-ModuleMember -Function Invoke-LearningGit, Get-LearningChapterCatalog, Get-LearningRemoteTags, Get-LearningSyncedHead
