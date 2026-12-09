# sourced by the bench scripts: HUB, STATE, RUNSET and helpers
HUB=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
STATE=$HUB/hub/.state; mkdir -p "$STATE"
WS=$HOME/orca/workspaces/aoc-2026
# runs RUNSET [RUN...]: prints "RUN|MODEL|EFFORT|TITLE" lines, optionally only the named runs
runs() {
  local f=$HUB/hub/bench/runs-$1.txt; shift
  grep -v '^#' "$f" | while IFS='|' read -r r m e t; do
    if [ $# -eq 0 ]; then echo "$r|$m|$e|$t"; else for x in "$@"; do [ "$x" = "$r" ] && echo "$r|$m|$e|$t"; done; fi
  done
}
quiet() { grep -v -E "subscri|event listen|misses changes"; }
gh_auth() {
  export GH_TOKEN=$(gh auth token --user RamsesKools)
  AUTH=$(printf 'x-access-token:%s' "$GH_TOKEN" | base64)
}
gp() { git -c credential.helper= -c "http.extraheader=Authorization: Basic $AUTH" "$@"; }
