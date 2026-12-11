"""usage: watch_cdx.py   prints a line whenever a Codex worker with a live workspace ends a turn or hits an error"""
import json
import time
from pathlib import Path

SESSIONS = Path.home() / ".codex-bench/sessions"
WS = str(Path.home() / "orca/workspaces/aoc-2026/day")
EVENTS = ("task_complete", "turn_aborted", "error", "stream_error")

seen = set()
while True:
    for f in SESSIONS.glob("*/*/*/rollout-*.jsonl"):
        lines = f.read_text().split("\n")[:-1]  # the last piece may be half written
        if not lines:
            continue
        cwd = json.loads(lines[0])["payload"].get("cwd", "")
        if not cwd.startswith(WS) or not Path(cwd).exists():
            continue
        for i, line in enumerate(lines):
            rec = json.loads(line)
            if rec.get("type") != "event_msg" or rec["payload"].get("type") not in EVENTS or (f, i) in seen:
                continue
            seen.add((f, i))
            p = rec["payload"]
            msg = " ".join(str(p.get("last_agent_message") or p.get("message") or p.get("reason") or "").split())
            print(f"{cwd[len(WS) - 3:]} {p['type']}: {msg[:400]}", flush=True)
    time.sleep(5)
