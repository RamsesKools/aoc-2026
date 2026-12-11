"""usage: watch_fh.py   prints a line whenever a FreeHand worker with a live workspace ends a turn or stalls"""
import json
import time
from pathlib import Path

RUNS = Path.home() / ".freehand-bench"
WS = Path.home() / "orca/workspaces/aoc-2026"
ENDS = ("assistant", "turn_end", "interrupt")

seen = set()
first = True
while True:
    for f in RUNS.glob("*/sessions/*/log/journal.jsonl"):
        name = f.parents[3].name.rsplit("-", 2)[0]
        lines = f.read_text().split("\n")[:-1]  # the last piece may be half written
        if not lines or not (WS / name).exists():
            continue
        last = json.loads(lines[-1])
        quiet = time.time() - f.stat().st_mtime
        # A reply is followed at once by its tool calls, so only a quiet one ends the turn
        if last["kind"] in ENDS and quiet > 10:
            kind = last["kind"]
        elif quiet > 900:
            kind = "stalled"
        else:
            continue
        if (f, len(lines), kind) not in seen:
            seen.add((f, len(lines), kind))
            if first and quiet > 120:  # old news when the watcher starts
                continue
            msg = " ".join(str(last.get("text") or last.get("summary") or "").split())
            print(f"{name} {kind}: {msg[:500]}", flush=True)
    first = False
    time.sleep(5)
