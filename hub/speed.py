"""Generation speed per model and provider from the worker transcripts, aggregated into results/speed.csv.

Usage: uv run python -m hub.speed
Only responses with 500+ output tokens count, pooled over effort levels and days. Writes aggregates only.
"""

import collections
import csv
import json
from datetime import datetime
from pathlib import Path

from hub.bench.record import session

HUB = Path(__file__).resolve().parent
RUNS = HUB.parent / "results/runs.csv"
OUT = HUB.parent / "results/speed.csv"
MIN_OUTPUT = 500
PROVIDER = {"CC": "Anthropic", "CDX": "Azure Foundry gateway", "GHCP": "GitHub Copilot", "FH": "GitHub Copilot"}


def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()


def fh(recs):
    for r in recs:
        if r["kind"] == "model_call" and r.get("latency_s"):
            yield r["latency_s"], r["output_tokens"]


def ghcp(recs):
    for r in recs:
        if r["type"] == "session.usage_record":
            u = r["data"]["usage"]
            yield u["duration"] / 1000, u["outputTokens"]


def cdx(recs):
    start = None
    for r in recs:
        p = r.get("payload") or {}
        kind = p.get("type")
        if kind == "task_started" or kind in ("function_call_output", "custom_tool_call_output"):
            start = ts(r["timestamp"])
        elif r.get("type") == "token_usage_record" and start:
            yield ts(r["timestamp"]) - start, p["usage"]["output_tokens"]
            start = ts(r["timestamp"])


def cc(recs):
    start, msgs = None, {}
    for r in recs:
        t = r.get("type")
        if t == "user":
            start = ts(r["timestamp"])
        elif t == "api-request" and "main" in r.get("querySource", ""):
            start = ts(r["timestamp"])
        elif t == "assistant" and start and r["message"].get("usage"):
            m = r["message"]
            first = msgs.setdefault(m["id"], [start, 0, None])
            first[1], first[2] = ts(r["timestamp"]), m["usage"]
    for begin, end, u in msgs.values():
        yield end - begin, u["output_tokens"]


PARSE = {"FH": fh, "GHCP": ghcp, "CDX": cdx, "CC": cc}


def provider(harness, model):
    return "Ollama (local)" if model.startswith("Qwen") else PROVIDER[harness]


def main():
    totals = collections.defaultdict(lambda: [0, 0, 0.0])
    missing, mismatch = [], []
    with open(RUNS, newline="") as f:
        for r in csv.DictReader(f):
            if r["valid"] != "yes":
                continue
            run = f"{r['harness']}-{r['model']}_{r['effort']}"
            try:
                path = session(f"{int(r['day']):02d}", run)
            except SystemExit:
                missing.append((r["day"], run))
                continue
            recs = [json.loads(line) for line in Path(path).read_text().splitlines()]
            calls = list(PARSE[r["harness"]](recs))
            if abs(len(calls) - int(r["calls"])) > max(2, 0.25 * int(r["calls"])):
                mismatch.append((r["day"], run, len(calls), r["calls"]))
                continue
            t = totals[(r["model"], provider(r["harness"], r["model"]))]
            for secs, out in calls:
                if out >= MIN_OUTPUT:
                    t[0] += 1
                    t[1] += out
                    t[2] += secs

    with open(OUT, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["model", "provider", "responses", "output_tokens", "seconds", "tokens_per_second"])
        for (model, prov), (n, out, secs) in sorted(totals.items()):
            w.writerow([model, prov, n, out, round(secs, 1), round(out / secs, 1)])
    print(f"wrote {OUT} ({len(totals)} rows)")
    print("missing transcripts", len(missing), missing[:5])
    print("call count mismatches", len(mismatch), mismatch[:5])


if __name__ == "__main__":
    main()
