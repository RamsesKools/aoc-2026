#!/bin/bash
# usage: commit.sh DAY2 RUN...   CC: asks the worker to commit. GHCP: the hub commits the solution folder itself
set -u; . "$(dirname "$0")/lib.sh"; DAY=$1; shift; N=${DAY#0}
for R in "$@"; do
  case $R in
    GHCP-*)
      W=$WS/day$DAY-$R
      git -C $W add days/day$DAY/solution-$R/ && git -C $W commit -q -m "Day $N solution"
      git -C $W log --oneline -1; git -C $W show --stat --format= HEAD ;;
    *)
      H=$(grep "^$R " $STATE/handles$N.txt | cut -d' ' -f2)
      orca terminal send --terminal $H --text "Part Two was correct. Commit only your own solution folder now: first 'git add days/day$DAY/solution-$R/', then 'git commit -m \"Day $N solution\"' as two separate commands (no &&, no git log or git show, no AI attribution). Tell me when done." --enter --json >/dev/null 2>&1
      echo "sent $R" ;;
  esac
done
