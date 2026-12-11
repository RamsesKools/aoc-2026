#!/bin/bash
# usage: launch.sh RUNSET DAY2 [RUN...]   starts the workers, appends "RUN HANDLE" to hub/.state/handlesN.txt
set -u; . "$(dirname "$0")/lib.sh"; SET=$1; DAY=$2; shift 2
OUT=$STATE/handles${DAY#0}.txt; touch "$OUT"
[ "$(runs "$SET" "$@" | grep -c '|qwen')" -le 1 ] || { echo "launch one local model at a time"; exit 1; }
runs "$SET" "$@" | while IFS='|' read -r R M E T; do
  P="You are a benchmark run for Advent of Code 2026 day $DAY. Read AGENTS.md, especially the Benchmark section, and follow the worker rules and flow. Your folder is days/day$DAY/solution-$R/. Do not use git, the hub commits for you."
  case $M in qwen*) bash "$(dirname "$0")/warm.sh" "$M" "$DAY" "$R" ;; esac
  case $R in
    CC-*) CMD="CLAUDE_CONFIG_DIR=\$HOME/.claude-bench CLAUDE_CODE_DISABLE_AUTO_MEMORY=1 claude --model $M --effort $E --permission-mode auto --tools 'Bash,Read,Edit,Write,Glob,Grep' --disable-slash-commands --strict-mcp-config --settings $HUB/hub/worker-settings.json \"$P Report to me in this chat when you are ready to submit an answer.\"" ;;
    CDX-*) CMD="$HUB/hub/codex-worker.sh $M $E \"$P Report to me in this chat when you are ready to submit an answer.\"" ;;
    GHCP-*) CMD="$HUB/hub/copilot-worker.sh $M $E \"$P Report to me in this chat when you are ready to submit an answer.\"" ;;
    FH-*) CMD="$HUB/hub/freehand-worker.sh $M $E \"$P Report to me in this chat when you are ready to submit an answer.\"" ;;
  esac
  H=$(orca terminal create --worktree "path:$WS/day$DAY-$R" --title "day$DAY $R" --command "$CMD" --json 2>&1 | quiet | python3 -c "import sys,json; print(json.load(sys.stdin)['result']['terminal']['handle'])")
  echo "$R $H" | tee -a "$OUT"
done
