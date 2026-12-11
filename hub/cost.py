"""Per-session cost and tokens of benchmark workers from codeburn.

Usage: uv run python -m hub.cost [--codex] [FROM [TO]]   (dates YYYY-MM-DD, default today)
Prints CSV: session, model, calls, input, output, reasoning, cache_write, cache_read, cost (codeburn currency).
"""

import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

FIELDS = ["inputTokens", "outputTokens", "reasoningTokens", "cacheWriteTokens", "cacheReadTokens", "cost"]
CODEX_MODELS = ["gpt-6-luna", "gpt-6.1-terra", "gpt-6.2-sol", "gpt-6.2-astra"]


def codex_env(home: Path) -> dict:
    """A throwaway codeburn config that prices the gateway's ai4ci-* models at list price, like the Claude runs."""
    config = {"currency": {"code": "EUR", "symbol": "€"}, "modelAliases": {f"ai4ci-{m}": m for m in CODEX_MODELS}}
    (home / ".config/codeburn").mkdir(parents=True)
    (home / ".config/codeburn/config.json").write_text(json.dumps(config))
    pricing = Path.home() / ".cache/codeburn/litellm-pricing.json"
    if pricing.exists():
        (home / ".cache/codeburn").mkdir(parents=True)
        shutil.copy(pricing, home / ".cache/codeburn")
    return {**os.environ, "HOME": str(home), "CODEX_HOME": str(Path.home() / ".codex-bench")}


def main() -> None:
    codex = "--codex" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--codex"][:2]
    window = ["--from", args[0], "--to", args[-1]] if args else []
    with tempfile.TemporaryDirectory() as tmp:
        env = codex_env(Path(tmp)) if codex else {**os.environ, "CLAUDE_CONFIG_DIR": str(Path.home() / ".claude-bench")}
        out = Path(tmp) / "export.json"
        subprocess.run(["codeburn", "export", "--format", "json", "--provider", "codex" if codex else "claude", *window, "-o", str(out)],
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
