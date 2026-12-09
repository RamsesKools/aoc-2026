"""active(): (day, run, handle) of every launched worker whose worktree still exists"""
from pathlib import Path

STATE = Path(__file__).resolve().parents[1] / ".state"
WS = Path.home() / "orca/workspaces/aoc-2026"


def active(day=None):
    out = []
    for f in sorted(STATE.glob("handles*.txt")):
        n = int(f.stem[len("handles"):])
        if day not in (None, "all") and int(day) != n:
            continue
        for line in f.read_text().splitlines():
            if line.strip():
                run, handle = line.split()
                if (WS / f"day{n:02d}-{run}").exists():
                    out.append((n, run, handle))
    return out
