#!/bin/bash
# usage: setup.sh RUNSET DAY2 [RUN...]   creates worktrees, hides hub material, copies the input
set -u; . "$(dirname "$0")/lib.sh"; SET=$1; DAY=$2; shift 2
runs "$SET" "$@" | while IFS='|' read -r R M E T; do
  orca worktree create --repo path:$HUB --name day$DAY-$R --branch day$DAY/$R --base-branch main --no-parent --setup skip --json 2>&1 | quiet | python3 -c "import sys,json; print('$R', json.load(sys.stdin).get('ok'))"
  W=$WS/day$DAY-$R
  git -C $W sparse-checkout set --no-cone '/*' '!/hub/' '!/results/' '!/days/*/solution-*/' '!/days/*/part2.md' "/days/day$DAY/solution-$R/"
  mkdir -p $W/inputs/day$DAY && cp $HUB/inputs/day$DAY/puzzle_input.txt $W/inputs/day$DAY/
done
