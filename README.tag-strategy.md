# Chapter-based learning tag strategy

This is a living 32-chapter curriculum. All planned chapters are listed in
`curriculum.json`; only chapters you actually start need directories under
`learning/`. Keep the working curriculum on `main`, use optional short-lived
work branches, and make small commits for each exercise or experiment.

## Layout

```text
databricks-brick-by-brick/
  curriculum.json
  README.md
  README.tag-strategy.md
  learning/
    01-data-engineering-foundations/
    ... (create other chapters when you start them)
  scripts/
    Complete-Chapter.ps1
    Get-LearningProgress.ps1
    LearningTags.psm1
  tests/
    Test-LearningTags.ps1
    git-smoke.sh
```

| Reference | Meaning |
| --- | --- |
| `main` | Integrated current learning state |
| `work/09-sql-and-spark-sql` | Optional in-progress branch |
| `v0.1.0` | Initial committed learning plan and current material, not completion |
| `chapter/01-data-engineering-foundations` | Immutable completed-chapter snapshot |
| `v1.0.0` | Optional reviewed release after all 32 chapters |

Tags point to commits of the entire repository, not to folders. Chapters
can be started and completed in any order. Never pre-create completion
tags or routinely move/delete published milestones.

## Curriculum contract

The manifest contains schemaVersion 1, chapterRoot "learning", and the
32 canonical folder names in numerical order (01–32). Keep their names
stable so existing tags stay associated with the right chapters.
The scripts read the manifest and the chapter directories from HEAD.
A chapter directory counts only if it exists in the committed Git tree;
Git does not track empty directories. Untracked and staged-only files
do not count. Unknown numbered directories under learning are rejected.
The manifest can be committed even if no chapter has been started.

| Status | Meaning |
| --- | --- |
| Planned | No matching committed directory and no published tag |
| In progress | Matching committed directory, no published tag |
| Completed | Matching committed directory and a published annotated tag |
| Invalid | Published lightweight tag, or published chapter tag without a matching committed directory |

Progress = Completed / 32 × 100. The report's structured output contains
Total, Planned, InProgress, Completed, Invalid, Percent and Chapters.
Unpublished local tags do not count. Git/network errors fail explicitly.

## Upgrade / first-time setup

Requires Git, PowerShell 7+, configured Git identity, permission to push,
and the repository layout above. When upgrading an earlier kit, replace
only the supplied scripts, tests and README.tag-strategy.md; add
curriculum.json to the repository root. Preserve existing README.md,
learning content, .gitignore and any other files.

Run integration tests before creating the first commit:

```powershell
pwsh -NoProfile -File ./tests/Test-LearningTags.ps1
# If your own trusted download is blocked by execution policy:
pwsh -NoProfile -ExecutionPolicy Bypass -File ./tests/Test-LearningTags.ps1
```

The test creates a temporary repository and local bare remote; it never
writes to the real GitHub repository.

Review initial contents for secrets, credentials and large files before
staging. If Git has not been initialized, run git init -b main; if origin
is missing, add the correct GitHub URL. Check whether origin already has
history, and if so inspect and reconcile it; do not force-push.

```powershell
git status
git remote -v
git branch --show-current
git ls-remote --heads origin
git add .
git diff --cached --stat
git diff --cached
git commit -m "Initialize Databricks learning curriculum"
git push -u origin main
```

If there are no new files to commit, skip the commit after reviewing
existing history. After the first push, check the manifest and progress:

```powershell
pwsh -NoProfile -ExecutionPolicy Bypass -File ./scripts/Get-LearningProgress.ps1
git tag --list v0.1.0
git ls-remote --tags origin refs/tags/v0.1.0 'refs/tags/v0.1.0^{}'
```

With only chapter 01 committed and no completion tags, expect 0 completed,
1 in progress, 31 planned, 0 invalid. When the initial commit includes the
manifest and the actual starting material, create an annotated baseline
tag (only if it does not already exist locally or remotely):

```powershell
git tag -a v0.1.0 -m "Initial 32-chapter curriculum and starting material"
git push origin refs/tags/v0.1.0:refs/tags/v0.1.0
git ls-remote --tags origin refs/tags/v0.1.0 'refs/tags/v0.1.0^{}'
```

## Everyday workflow

Create a chapter folder and its first real file when you begin the
chapter. Commit each meaningful work step, and push or merge onto main.

```powershell
git switch main
git pull --ff-only origin main
# Optional: git switch -c work/09-sql-and-spark-sql
# Create and develop learning/09-sql-and-spark-sql.
# Commit work and merge any work branch into main, then:
git push origin main

pwsh -NoProfile -ExecutionPolicy Bypass -File ./scripts/Get-LearningProgress.ps1
# Only once chapter 09 is actually complete:
pwsh -NoProfile -ExecutionPolicy Bypass -File ./scripts/Complete-Chapter.ps1 -Chapter 9 -WhatIf
pwsh -NoProfile -ExecutionPolicy Bypass -File ./scripts/Complete-Chapter.ps1 -Chapter 9
```

Completion requires clean main matching the current remote main SHA,
a valid committed manifest and a committed directory for that chapter.
The explicit confirmation declares chapter completion; the script cannot
judge your mastery or content quality. It pushes only the exact annotated
tag and never force-updates it. A failed push may leave a local-only
annotated tag; retry only if it points to the exact synchronized HEAD.
Existing remote tags and conflicting local tags are rejected.

For programmatic use, run in a PowerShell session that permits trusted scripts:

```powershell
./scripts/Get-LearningProgress.ps1 -AsObject | ConvertTo-Json -Depth 5
```

Progress reads local HEAD and live remote tag refs. Use an up-to-date main
checkout. It checks matching directory existence and annotation, not tag
signatures or the ancestry/type of arbitrary externally created annotated
tags. For normal use, publish chapter tags exclusively with Complete-Chapter.

## Validation

The PowerShell test exercises manifest-only, one-chapter and incremental
layouts, untracked/staged-only changes, malformed/duplicate manifest,
unknown directory, planned completion rejection, WhatIf, dirty/unsynced
main, exact annotated tag, duplicate prevention, lightweight tags,
local-only tags and retry, and remote tags missing a corresponding chapter.
The Bash smoke test validates Git and manifest plumbing independently.
No extra PowerShell modules are required.


## GitHub planning and synchronization

The [Learning Roadmap](https://github.com/users/CagriCatik/projects/4) contains all 32 chapter issues, grouped into eight [milestones](https://github.com/CagriCatik/databricks-brick-by-brick/milestones). The project uses Todo (Planned), In Progress, Review and Done (Completed). Move work to In Progress/Review yourself; the Item closed workflow moves completed issues to Done automatically. Auto-close issue and issue-status sync are disabled so dragging a card does not close its issue.

`github-learning.json` maps each manifest chapter to the actual GitHub issue and milestone IDs. Do not change the chapter marker in the issue description. Git tags are the canonical completion record; GitHub issues and project items are planning views, not independent evidence of completion.

| Phase | Chapters | Milestone |
| --- | --- | --- |
| Data Engineering & Cloud Foundations | 01–06 | 1 |
| Spark & Distributed Processing | 07–10 | 2 |
| Lakehouse Architecture & Governance | 11–15 | 3 |
| Data Ingestion & Medallion Architecture | 16–19 | 4 |
| Advanced Pipelines & Orchestration | 20–24 | 5 |
| Performance, Security & Testing | 25–27 | 6 |
| DevOps & Production Engineering | 28–30 | 7 |
| Analytics & Machine Learning | 31–32 | 8 |

### Local authentication (once)

Install the official GitHub CLI if missing and authenticate using your own account. Do not commit credentials or tokens.

```powershell
gh auth login --hostname github.com --web
gh auth status --hostname github.com
```

The account must have write access to issues in this repository. No project API token is needed because the project workflow observes issue closure.

### Complete and sync

```powershell
git switch main
git pull --ff-only origin main
# Commit and push your reviewed learning material first.
pwsh -NoProfile -ExecutionPolicy Bypass -File ./scripts/Complete-Chapter.ps1 -Chapter 1
```

The command creates and verifies the remote annotated tag, then closes the mapped issue only after checking the tag's commit is in main and includes the chapter directory. It verifies the issue number, canonical marker, milestone, and closure state. GitHub then updates the project status and milestone percentage. Review the issue checklist before completion. The script does not judge mastery or automatically check checklist items.

If the tag push succeeds but API sync fails, the tag remains published. Do not recreate it. Correct the authentication or mapping problem and rerun:

```powershell
pwsh -NoProfile -ExecutionPolicy Bypass -File ./scripts/Sync-LearningGitHub.ps1 -Chapter 1
# Preview all eligible closes, then reconcile (no new tags).
pwsh -NoProfile -ExecutionPolicy Bypass -File ./scripts/Sync-LearningGitHub.ps1 -WhatIf
pwsh -NoProfile -ExecutionPolicy Bypass -File ./scripts/Sync-LearningGitHub.ps1
```

The sync is idempotent; already completed issues are not written again. It never reopens issues, moves tags, closes a planned chapter, or auto-closes a whole milestone. Close milestones manually once their assigned issues are complete. If a valid tag commit is missing locally, fetch tags with `git fetch origin --tags` and retry. `Complete-Chapter.ps1 -SkipGitHubSync` is an explicit opt-out; use the sync command later to reconcile. Progress output includes the issue and milestone numbers without requiring GitHub CLI.

### Validation

```powershell
pwsh -NoProfile -ExecutionPolicy Bypass -File ./tests/Test-LearningTags.ps1
pwsh -NoProfile -ExecutionPolicy Bypass -File ./tests/Test-LearningGitHub.ps1
```

Both test scripts use isolated temporary Git repositories. The second uses a mock GitHub API and verifies planned/missing tags, historical directory existence, mismatched issue or milestone, dry run and duplicate close protection. The Learning tag tests GitHub Actions workflow runs the tests on Windows and Ubuntu without closing any live issues.
