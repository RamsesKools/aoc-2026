"""Tokens and cost of FreeHand worker sessions, summed from their model calls.

Usage: uv run python -m hub.freehand_cost JOURNAL.jsonl...
Prints CSV: session, model, calls, input, output, reasoning, cache_write, cache_read, cost.
Cost is in USD, 0 for local models. Input excludes cached tokens, like the Claude columns.
"""

import csv
import json
import sys
from pathlib import Path


def usage(journal: Path) -> list:
    records = map(json.loads, journal.read_text().splitlines())
    calls = [r for r in records if r["kind"] == "model_call"]

    def total(key: str) -> int:
        return sum(r[key] for r in calls)

    return [
        journal.resolve().parents[1].name,
        calls[-1]["request_model"] if calls else "",
        len(calls),
        total("input_tokens") - total("cached_tokens") - total("cache_write_tokens"),
        total("output_tokens"),
        total("reasoning_tokens"),
        total("cache_write_tokens"),
        total("cached_tokens"),
        round(sum(r["cost_usd"] or 0 for r in calls), 4),
    ]


def main() -> None:
    writer = csv.writer(sys.stdout)
    writer.writerow(["session", "model", "calls", "input", "output", "reasoning", "cache_write", "cache_read", "cost"])
    for path in sys.argv[1:]:
        writer.writerow(usage(Path(path)))


if __name__ == "__main__":
    main()
