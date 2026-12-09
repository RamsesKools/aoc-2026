#!/bin/bash
# usage: warm.sh MODEL DAY2 RUN   unloads every Ollama model, loads MODEL and logs the load time to hub/.state/coldstart.csv
set -eu; . "$(dirname "$0")/lib.sh"; M=$1; DAY=$2; R=$3
ollama ps | awk 'NR>1{print $1}' | while read -r x; do ollama stop "$x" >/dev/null 2>&1; done
L=$(curl -s localhost:11434/api/generate -d "{\"model\":\"$M\",\"prompt\":\"hi\",\"stream\":false,\"options\":{\"num_predict\":1}}" \
  | python3 -c "import sys,json; print(round(json.load(sys.stdin)['load_duration']/1e9,1))")
F=$STATE/coldstart.csv; [ -f "$F" ] || echo "day,run,model,load_seconds" > "$F"
echo "${DAY#0},$R,$M,$L" >> "$F"
echo "warm $R: load ${L}s"
