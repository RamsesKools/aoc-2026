#!/bin/bash
# usage: ship.sh RUNSET DAY2 RUN "PR BODY NOTE"   writes the PR body, commits results, opens the PR, merges it and cleans up
set -u; . "$(dirname "$0")/lib.sh"; SET=$1; DAY=$2; R=$3; NOTE=${4:-clean}; N=${DAY#0}
T=$(runs "$SET" "$R" | cut -d'|' -f4)
python3 - "$HUB/results/runs.csv" "$N" "$R" "$STATE/pr$N-$R.md" "$T" "$NOTE" <<'P'
import csv, sys
f, n, run, out, title, note = sys.argv[1:]
h, rest = run.split("-", 1); model, eff = rest.rsplit("_", 1)
r = [x for x in csv.DictReader(open(f)) if (x["day"], x["harness"], x["model"], x["effort"]) == (n, h, model, eff)][-1]
w = lambda k: f"{r[f'part{k}_attempts']} attempt(s), " + ("correct" if r[f"part{k}_correct"] == "yes" else "failed")
open(out, "w").write(f"Day {n}, {title}.\n\n- Part 1: {w(1)}.\n- Part 2: {w(2)}.\n- Audit: {note}.\n")
P
cd "$HUB"; git add results || exit 1
git diff --cached --quiet || git commit -q -m "Record day $N $R result" || exit 1
bash "$HUB/hub/bench/pr.sh" "$SET" "$N" "$DAY" "$R" 2>&1 | tail -1
gh_auth
PR=$(gh pr list --repo RamsesKools/aoc-2026 --state open --json number,headRefName --jq ".[]|select(.headRefName==\"day$DAY/$R\")|.number" 2>&1 | quiet)
echo "PR=$PR"
bash "$HUB/hub/bench/merge.sh" "$SET" "$DAY" "$PR" "$PR" "$R" 2>&1 | grep -E "MERGED|Deleted|fatal" | head -3
