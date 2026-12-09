"""usage: watch.py DAYNUM [RUN...]   prints "idle RUN" when a worker screen stops changing (about 20s), re-arms on change"""
import json, subprocess, sys, time
from pathlib import Path

NOISE = ("subscri", "event listen", "misses changes")
state = Path(__file__).resolve().parents[1] / ".state" / f"handles{sys.argv[1]}.txt"
only = set(sys.argv[2:])
pairs = [l.split() for l in state.read_text().splitlines() if l.strip()]
pairs = [p for p in pairs if not only or p[0] in only]
last, still, idle = {}, {}, set()
while True:
    for run, handle in pairs:
        out = subprocess.run(["orca", "terminal", "read", "--terminal", handle, "--screen", "--json"], capture_output=True, text=True).stdout
        out = "\n".join(l for l in out.splitlines() if not any(k in l for k in NOISE))
        try:
            tail = json.loads(out)["result"]["terminal"]["tail"]
            tail = "\n".join(tail) if isinstance(tail, list) else tail
        except Exception:
            continue
        if tail == last.get(run):
            still[run] = still.get(run, 0) + 1
            if still[run] >= 4 and run not in idle:
                idle.add(run)
                print("idle", run, flush=True)
        else:
            last[run], still[run] = tail, 0
            idle.discard(run)
    time.sleep(5)
