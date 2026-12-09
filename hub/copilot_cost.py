"""Tokens and cost of Copilot CLI worker sessions, summed from their usage records.

Usage: uv run python -m hub.copilot_cost EVENTS.jsonl...
Prints CSV: session, model, calls, input, output, reasoning, cache_write, cache_read, cost.
Cost is in AI credits, 0 for local models. Input excludes cached tokens, like the Claude columns.
"""

import csv
import json
import sys
from pathlib import Path


def usage(events: Path) -> list:
    totals = {"model": "", "calls": 0, "input": 0, "output": 0, "reasoning": 0, "cache_write": 0, "cache_read": 0, "cost": 0.0}
    for line in events.read_text().splitlines():
        rec = json.loads(line)
        if rec["type"] != "session.usage_record":
            continue
        u = rec["data"]["usage"]
        tokens = {d["tokenType"]: d["tokenCount"] for d in u.get("copilotUsage", {}).get("tokenDetails", [])}
        totals["model"] = u["model"]
        totals["calls"] += 1
        totals["input"] += tokens.get("input", u["inputTokens"] - u.get("cacheReadTokens", 0))
        totals["output"] += u["outputTokens"]
        totals["reasoning"] += u.get("reasoningTokens", 0)
        totals["cache_write"] += u.get("cacheWriteTokens", 0)
        totals["cache_read"] += u.get("cacheReadTokens", 0)
        totals["cost"] += u.get("copilotUsage", {}).get("totalNanoAiu", 0) / 1e9
    return [events.parent.name, *(round(v, 4) if k == "cost" else v for k, v in totals.items())]


def main() -> None:
    writer = csv.writer(sys.stdout)
    writer.writerow(["session", "model", "calls", "input", "output", "reasoning", "cache_write", "cache_read", "cost"])
    for path in sys.argv[1:]:
        writer.writerow(usage(Path(path)))


if __name__ == "__main__":
    main()
