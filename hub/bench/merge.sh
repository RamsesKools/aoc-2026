#!/bin/bash
# usage: merge.sh RUNSET DAY2 FIRSTPR LASTPR [RUN...]   merges, removes worktrees and branches, fast-forwards main
set -u; . "$(dirname "$0")/lib.sh"; SET=$1; DAY=$2; A=$3; B=$4; shift 4
cd "$HUB"; gh_auth
for P in $(seq $A $B); do gh pr merge $P --repo RamsesKools/aoc-2026 --merge 2>&1 | quiet; done
runs "$SET" "$@" | while IFS='|' read -r R M E T; do
  orca worktree rm --worktree "path:$WS/day$DAY-$R" --force --delete-branch --json 2>&1 | quiet | grep -E '"ok"'
  git branch -D "day$DAY/$R" 2>&1 | tail -1
  gp push origin --delete "day$DAY/$R" 2>&1 | tail -1
done
gp fetch origin 2>&1 | tail -1
git merge --ff-only origin/main 2>&1 | tail -1
gh pr list --repo RamsesKools/aoc-2026 --state merged --limit 5 --json number,state 2>&1 | quiet
git worktree list; git branch -a; git status --short
