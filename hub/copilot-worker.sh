#!/bin/bash
# usage: copilot-worker.sh MODEL EFFORT|- "STARTER PROMPT"   (COPILOT_WORKER_FLAG=-p for a non-interactive run)
set -eu
MODEL=$1; EFFORT=$2; PROMPT=$3
export COPILOT_HOME=$HOME/.copilot-bench
ARGS=(--model "$MODEL" --no-auto-update --disable-builtin-mcps
  --available-tools bash read_bash stop_bash list_bash view create edit grep glob
  --allow-tool='shell' --allow-tool='write')
for c in "git branch" "git worktree" "git fetch" "git ls-remote" "git remote" "git for-each-ref" "git show-ref" \
  "git reflog" "git checkout" "git switch" "git show" "git cat-file" "git ls-tree" "git archive" "git restore" \
  "git read-tree" "git sparse-checkout" "git log" "git grep" "git rev-list" "git push" "git -C" "git --git-dir" \
  "git -c" "git --work-tree" "curl" "wget" "gh"; do
  ARGS+=(--deny-tool "shell($c)")
done
[ "$EFFORT" = "-" ] || ARGS+=(--reasoning-effort "$EFFORT")
case "$MODEL" in
  qwen*)
    export COPILOT_OFFLINE=true COPILOT_PROVIDER_BASE_URL=http://127.0.0.1:11434/v1 COPILOT_MODEL=$MODEL \
      COPILOT_PROVIDER_MAX_PROMPT_TOKENS=200000 COPILOT_NATIVE_HTTP_TIMEOUT_MS=3600000 ;;
esac
exec copilot "${ARGS[@]}" "${COPILOT_WORKER_FLAG:--i}" "$PROMPT"
