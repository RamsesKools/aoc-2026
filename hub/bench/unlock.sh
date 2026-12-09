#!/bin/bash
# usage: unlock.sh DAY2 [RUN...]   copies part2.md into the workers and tells them
set -u; . "$(dirname "$0")/lib.sh"; DAY=$1; shift
while read -r R H; do
  if [ $# -gt 0 ]; then case " $* " in *" $R "*) ;; *) continue;; esac; fi
  cp $HUB/days/day$DAY/part2.md $WS/day$DAY-$R/days/day$DAY/part2.md
  orca terminal send --terminal $H --text "Part One was correct. part2.md is now in days/day$DAY/. Solve Part Two and report when you are ready to submit an answer." --enter --json >/dev/null 2>&1
  echo "sent $R"
done < "$STATE/handles${DAY#0}.txt"
