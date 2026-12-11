#!/bin/bash
# Writes ~/.codex-bench/config.toml. The model provider comes from ~/.codex/config.toml, to keep it out of the repo.
set -eu
OUT=$HOME/.codex-bench/config.toml
mkdir -p "$HOME/.codex-bench"
umask 077
{ cat "$(dirname "$0")/codex-config.toml"; echo
  awk '/^\[/ { p = ($0 ~ /^\[model_providers\.foundry[].]/) } p' "$HOME/.codex/config.toml"
  # Worktrees inherit the trust of the main repo, so workers get no trust prompt
  printf '\n[projects."%s"]\ntrust_level = "trusted"\n' "$(cd "$(dirname "$0")/.." && pwd)"; } > "$OUT"
grep -q '^\[model_providers\.foundry\]' "$OUT" || { echo "no foundry provider in ~/.codex/config.toml"; exit 1; }
echo "wrote $OUT"
