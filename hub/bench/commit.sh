#!/bin/bash
# usage: commit.sh DAY2 RUN...   the hub commits each worker's solution folder on its branch
set -u; . "$(dirname "$0")/lib.sh"; DAY=$1; shift; N=${DAY#0}
for R in "$@"; do
  W=$WS/day$DAY-$R
  git -C $W add days/day$DAY/solution-$R/ && git -C $W commit -q -m "Day $N solution"
  git -C $W log --oneline -1; git -C $W show --stat --format= HEAD
done
