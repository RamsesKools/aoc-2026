"""Per-session cost and tokens of benchmark workers from codeburn.

Usage: uv run python -m hub.cost [FROM [TO]]   (dates YYYY-MM-DD, default today)
Prints CSV: session, model, calls, input, output, reasoning, cache_write, cache_read, cost (codeburn currency).
"""

import csv
import json
import os
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

FIELDS = ["inputTokens", "outputTokens", "reasoningTokens", "cacheWriteTokens", "cacheReadTokens", "cost"]


def main() -> None:
    args = sys.argv[1:3]
    window = ["--from", args[0], "--to", args[-1]] if args else []
    env = {**os.environ, "CLAUDE_CONFIG_DIR": str(Path.home() / ".claude-bench")}
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "export.json"
        subprocess.run(["codeburn", "export", "--format", "json", "--provider", "claude", *window, "-o", str(out)],
                       env=env, check=True, capture_output=True)
        records = json.loads(out.read_text())["records"]
    totals: dict[str, dict] = defaultdict(lambda: {"model": "", "calls": 0, **{f: 0 for f in FIELDS}})
    for r in records:
        t = totals[r["sessionId"]]
        t["model"], t["calls"] = r["model"], t["calls"] + 1
        for f in FIELDS:
            t[f] += r[f]
    writer = csv.writer(sys.stdout)
    writer.writerow(["session", "model", "calls", "input", "output", "reasoning", "cache_write", "cache_read", "cost"])
    for sid, t in totals.items():
        writer.writerow([sid, t["model"], t["calls"], *(round(t[f], 4) if f == "cost" else t[f] for f in FIELDS)])


if __name__ == "__main__":
    main()
