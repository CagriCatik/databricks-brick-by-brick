#!/usr/bin/env bash
set -euo pipefail
source_dir=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
git init -q --bare "$tmp/remote.git"
git init -q -b main "$tmp/repo"
cd "$tmp/repo"
git config user.name "Learning Test"
git config user.email "test@example.invalid"
git remote add origin "$tmp/remote.git"
cp "$source_dir/curriculum.json" .
python3 - <<'PY'
import json,re
m=json.load(open('curriculum.json'))
assert m['schemaVersion']==1 and m['chapterRoot']=='learning'
assert len(m['chapters'])==32 and len(set(m['chapters']))==32
for i,name in enumerate(m['chapters'],1):
    assert re.fullmatch(fr'{i:02d}-[a-z0-9]+(?:-[a-z0-9]+)*',name)
PY
git add curriculum.json
git commit -qm "Planned curriculum"
git push -q -u origin main
test -z "$(git ls-tree --name-only HEAD -- learning)"
test -z "$(git ls-remote --tags origin)"
chapter=$(python3 -c 'import json; print(json.load(open("curriculum.json"))["chapters"][0])')
mkdir -p "learning/$chapter"
printf '%s\n' 'Chapter 01' > "learning/$chapter/README.md"
test -z "$(git ls-tree --name-only HEAD -- learning)"
git add learning
test -z "$(git ls-tree --name-only HEAD -- learning)"
git commit -qm "Start first chapter"
git push -q origin main
test "$(git ls-tree -d --name-only HEAD:learning)" = "$chapter"
test "$(git show HEAD:curriculum.json)" = "$(cat curriculum.json)"
head=$(git rev-parse HEAD)
test "$(git ls-remote --heads origin refs/heads/main | cut -f1)" = "$head"
git tag -a v0.1.0 -m "Initial curriculum with chapter 01"
git push -q origin refs/tags/v0.1.0:refs/tags/v0.1.0
test -z "$(git ls-remote --tags origin 'refs/tags/chapter/*')"
git commit -q --allow-empty -m "Practice step"
git push -q origin main
head=$(git rev-parse HEAD)
ref="refs/tags/chapter/$chapter"
git tag -a "chapter/$chapter" "$head" -m "Completed chapter"
git push -q origin "$ref:$ref"
test "$(git cat-file -t "$ref")" = tag
test "$(git ls-remote --tags origin "$ref" | cut -f1)" = "$(git rev-parse "$ref")"
test "$(git ls-remote --tags origin "$ref^{}" | cut -f1)" = "$head"
second=$(python3 -c 'import json; print(json.load(open("curriculum.json"))["chapters"][8])')
mkdir -p "learning/$second"
printf '%s\n' 'Chapter 09' > "learning/$second/README.md"
git add learning
git commit -qm "Start chapter 09"
git push -q origin main
test "$(git ls-tree -d --name-only HEAD:learning | wc -l)" -eq 2
git tag "chapter/$second"
git push -q origin "refs/tags/chapter/$second"
test -z "$(git ls-remote --tags origin "refs/tags/chapter/$second^{}")"
git tag -a "chapter/$chapter" -f -m "Conflict" >/dev/null
if git push -q origin "$ref:$ref" 2>/dev/null; then
  echo "FAIL: remote milestone overwritten"; exit 1
fi
test "$(git ls-remote --tags origin "$ref^{}" | cut -f1)" = "$head"
echo "PASS: manifest shape, zero/one/two committed chapters, untracked/staged-only exclusion, exact HEAD and remote refs, baseline exclusion, annotation, and non-forced overwrite rejection."
