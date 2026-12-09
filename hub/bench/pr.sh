#!/bin/bash
# usage: pr.sh RUNSET N DAY2 [RUN...]   pushes main and the branches, opens PRs from hub/.state/prN-RUN.md
set -u; . "$(dirname "$0")/lib.sh"; SET=$1; N=$2; DAY=$3; shift 3
cd "$HUB"; gh_auth
gp push origin main 2>&1 | tail -2
runs "$SET" "$@" | while IFS='|' read -r R M E T; do gp push origin "day$DAY/$R" 2>&1 | tail -1; done
runs "$SET" "$@" | while IFS='|' read -r R M E T; do
  gh pr create --repo RamsesKools/aoc-2026 --base main --head "day$DAY/$R" --title "Day $N: $T" --body-file "$STATE/pr$N-$R.md" 2>&1 | quiet | tail -1
done
