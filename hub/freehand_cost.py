"""Tokens and cost of FreeHand worker sessions, summed from their model calls.

Usage: uv run python -m hub.freehand_cost JOURNAL.jsonl...
Prints CSV: session, model, calls, input, output, reasoning, cache_write, cache_read, cost.
Cost is in AI credits, 0 for local models. Input excludes cached tokens, like the Claude columns.
"""

import csv
import json
import sys
from pathlib import Path

# AI credits per 1M tokens (input, cache write, cache read, output), Copilot list prices of 2026-12-11
PRICES = {
    "claude-haiku-5.5": (10, 12.5, 1, 50),
    "claude-sonnet-5.5": (200, 250, 10, 1000),
    "claude-opus-5.5": (400, 500, 20, 2000),
    "gpt-6-luna": (10, 12.5, 1, 50),
    "gpt-6.1-terra": (100, 125, 5, 500),
    "gpt-6.2-sol": (200, 250, 10, 1000),
    "mai-code-2-flash": (5, 0, 0.5, 25),  # includes the 50% promo
    "gemini-4-hydrogen": (150, 0, 7.5, 750),
    "gemini-4-neon": (300, 0, 15, 1500),
    "gemini-4-carbon": (400, 0, 20, 2000),
    "gemini-4-argon": (400, 0, 20, 2000),
}
# Higher prices above this prompt size. The other models' limits are above the worker's context window.
LONG_PRICES = {"claude-haiku-5.5": (100_000, (50, 62.5, 5, 250))}


def credits(call: dict) -> float:
    model = call["request_model"]
    if model.startswith("qwen"):
        return 0
    prices = PRICES[model]
    limit, long_prices = LONG_PRICES.get(model, (None, None))
    if limit and call["input_tokens"] > limit:
        prices = long_prices
    fresh = call["input_tokens"] - call["cached_tokens"] - call["cache_write_tokens"]
    tokens = (fresh, call["cache_write_tokens"], call["cached_tokens"], call["output_tokens"])
    return sum(t * p for t, p in zip(tokens, prices)) / 1e6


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
        round(sum(map(credits, calls)), 4),
    ]


def main() -> None:
    writer = csv.writer(sys.stdout)
    writer.writerow(["session", "model", "calls", "input", "output", "reasoning", "cache_write", "cache_read", "cost"])
    for path in sys.argv[1:]:
        writer.writerow(usage(Path(path)))


if __name__ == "__main__":
    main()
