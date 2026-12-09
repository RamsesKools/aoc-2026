"""usage: readscreens.py DAYNUM [LINES]   prints the last lines of every worker terminal of that day"""
import json, subprocess, sys
from pathlib import Path

NOISE = ("subscri", "event listen", "misses changes")
state = Path(__file__).resolve().parents[1] / ".state" / f"handles{sys.argv[1]}.txt"
n = int(sys.argv[2]) if len(sys.argv) > 2 else 12
for line in state.read_text().splitlines():
    run, handle = line.split()
    out = subprocess.run(["orca", "terminal", "read", "--terminal", handle, "--screen", "--json"], capture_output=True, text=True).stdout
    out = "\n".join(l for l in out.splitlines() if not any(k in l for k in NOISE))
    try:
        tail = json.loads(out)["result"]["terminal"]["tail"]
        if isinstance(tail, list):
            tail = "\n".join(tail)
    except Exception:
        tail = "ERR " + out[:300]
    print("==", run)
    print("\n".join([l for l in tail.splitlines() if l.strip()][-n:]))
