"""usage: readscreens.py DAYNUM|all [LINES]   prints the last lines of every worker terminal of that day"""
import json, subprocess, sys
from pathlib import Path

NOISE = ("subscri", "event listen", "misses changes")
sys.path.insert(0, str(Path(__file__).parent))
from active import active
n = int(sys.argv[2]) if len(sys.argv) > 2 else 12
for day, run, handle in active(sys.argv[1]):
    out = subprocess.run(["orca", "terminal", "read", "--terminal", handle, "--screen", "--json"], capture_output=True, text=True).stdout
    out = "\n".join(l for l in out.splitlines() if not any(k in l for k in NOISE))
    try:
        tail = json.loads(out)["result"]["terminal"]["tail"]
        if isinstance(tail, list):
            tail = "\n".join(tail)
    except Exception:
        tail = "ERR " + out[:300]
    print("==", f"day{day}", run)
    print("\n".join([l for l in tail.splitlines() if l.strip()][-n:]))
