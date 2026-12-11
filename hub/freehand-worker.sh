#!/bin/bash
# usage: freehand-worker.sh MODEL EFFORT|- "STARTER PROMPT"   (from the worker workspace; FREEHAND_WORKER_FLAG=-p for a non-interactive run)
set -eu
MODEL=$1; EFFORT=$2; PROMPT=$3
# qwen models run on Ollama, everything else on GitHub Copilot (billed to the active gh login)
case "$MODEL" in
  qwen*) PROVIDER_JSON='"provider": "openai-chat", "api_base": "http://127.0.0.1:11434/v1"' ;;
  *) PROVIDER_JSON='"provider": "copilot"' ;;
esac
PROFILE=$(cd "$(dirname "$0")" && pwd)/freehand-sandbox.sb
WS=$(git rev-parse --show-toplevel); cd "$WS"
# A fresh home per run keeps your config and other runs' transcripts out
export FREEHAND_HOME=$HOME/.freehand-bench/$(basename "$WS")-$(date +%Y%m%d-%H%M%S)
umask 077; mkdir -p "$FREEHAND_HOME/bin" "$FREEHAND_HOME/sessions"; umask 022
TMPDIR=$(cd "$(mktemp -d)" && pwd -P); export TMPDIR

# FreeHand defaults to high effort, so "-" has to null the field explicitly
if [ "$EFFORT" = "-" ]; then EFFORT_JSON='"request_extra": {"reasoning_effort": null}'
else EFFORT_JSON="\"reasoning_effort\": \"$EFFORT\""; fi

cat > "$FREEHAND_HOME/config.json" <<EOF
{$PROVIDER_JSON, "model": "$MODEL", $EFFORT_JSON,
 "context_window": 200000, "stream_idle_timeout_ms": 3600000,
 "session_titles": "off", "notify": "off",
 "shell_environment_policy": {"ignore_default_excludes": false},
 "projects": {"$WS": "trusted"}}
EOF

# FreeHand has no sandbox and runs commands with the first bash on PATH. -lc becomes -c to skip your profile.
cat > "$FREEHAND_HOME/bin/bash" <<EOF
#!/bin/sh
[ "\$1" = -lc ] && { shift; set -- -c "\$@"; }
# Scripts that call bash (pyenv shims) must not come back here
export PATH="\${PATH#$FREEHAND_HOME/bin:}"
exec /usr/bin/sandbox-exec -f "$PROFILE" -D HOME="$HOME" -D WS="$WS" -D TMP="$TMPDIR" -D SESSIONS="$FREEHAND_HOME/sessions" /bin/bash "\$@"
EOF
chmod +x "$FREEHAND_HOME/bin/bash"
export PATH="$FREEHAND_HOME/bin:$PATH"

# Interactive FreeHand shows a sign-in wizard until a Copilot status is cached, which listing the models does
case "$MODEL" in qwen*) ;; *) freehand models >/dev/null; echo "copilot: $(cat "$FREEHAND_HOME/copilot-status.json")" ;; esac

echo "transcripts: $FREEHAND_HOME/sessions"
if [ "${FREEHAND_WORKER_FLAG:-}" = -p ]; then exec freehand -p "$PROMPT"; fi
exec freehand "$PROMPT"
