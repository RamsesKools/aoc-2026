#!/bin/bash
# usage: codex-worker.sh MODEL EFFORT "STARTER PROMPT"   (from the worker workspace; CODEX_WORKER_CMD=exec for a non-interactive run)
set -eu
export CODEX_HOME=$HOME/.codex-bench
# A private temp dir per run, so runs can't leave files for each other
TMPDIR=$(mktemp -d); export TMPDIR
if [ "${CODEX_WORKER_CMD:-}" = exec ]; then MODE=exec; else MODE=--no-daemon; fi
exec codex $MODE -m "$1" -c model_reasoning_effort="\"$2\"" "$3"
