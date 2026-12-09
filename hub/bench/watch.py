"""usage: watch.py DAYNUM|all [RUN...]   prints "idle RUN" when a worker screen stops changing (about 20s), re-arms on change"""
import json, subprocess, sys, time
from pathlib import Path

NOISE = ("subscri", "event listen", "misses changes")
sys.path.insert(0, str(Path(__file__).parent))
from active import active
only = set(sys.argv[2:])
last, still, idle = {}, {}, set()
while True:
    for day, run, handle in active(sys.argv[1]):
        if only and run not in only:
            continue
        run = f"day{day} {run}"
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
