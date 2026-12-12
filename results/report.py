# /// script
# requires-python = ">=3.12"
# dependencies = ["altair>=5.4", "vl-convert-python>=1.7"]
# ///
"""Charts, REPORT.md and report.html from results/runs.csv and results/speed.csv.

Usage: uv run results/report.py
"""

import csv
import statistics
from collections import defaultdict
from pathlib import Path

import altair as alt

HERE = Path(__file__).resolve().parent
CHARTS = HERE / "charts"
DAYS = 12
SINGLE_PART_DAYS = {12}
USD_EUR = 0.92123
USD_PER_CREDIT = 0.01
EFFORTS = ["low", "high", "xhigh", "default"]
HARNESS = {"CC": "Claude Code", "CDX": "Codex", "GHCP": "Copilot CLI", "FH": "FreeHand"}
NAMES = {
    "Haiku_5_5": "Haiku 5.5", "Sonnet_5_5": "Sonnet 5.5", "Opus_5_5": "Opus 5.5",
    "GPT_6_Luna": "Luna 6", "GPT_6_1_Terra": "Terra 6.1", "GPT_6_2_Sol": "Sol 6.2",
    "Gemini_4_Hydrogen": "Hydrogen 4", "Gemini_4_Neon": "Neon 4", "Gemini_4_Argon": "Argon 4", "Gemini_4_Carbon": "Carbon 4",
    "MAI_Code_2_Flash": "MAI Code 2", "Qwen3_8_27b": "Qwen 3.8", "Qwen4_35b_a3b": "Qwen 4",
}
MODELS = list(NAMES)
PREFIX = [("Haiku", "Claude"), ("Sonnet", "Claude"), ("Opus", "Claude"), ("GPT", "GPT"), ("Gemini", "Gemini"), ("MAI", "MAI"), ("Qwen", "Qwen")]
TOKENS = [("Input", "input", "#257de0"), ("Output", "output", "#f47230"), ("Cache write", "cache_write", "#00b894"), ("Cache read", "cache_read", "#b4b4b4")]
STATUS = ["First try", "Retry", "Failed", "Not run"]
STATUS_COLOR = ["#d9d9d9", "#f2a600", "#d03b3b", "#ffffff"]


def y_axis(labels):
    return alt.Y("label:N", sort=labels, title=None, axis=alt.Axis(labelLimit=400))


def family(model):
    return next((f for p, f in PREFIX if model.startswith(p)), model)


def model_name(model):
    return NAMES.get(model, model.replace("_", " "))


def effort_name(effort):
    return "" if effort == "default" else f" {effort}"


def label(key, days=DAYS):
    harness, model, effort = key
    partial = f" ({days}/{DAYS} days)" if days < DAYS else ""
    return f"{model_name(model)}{effort_name(effort)}, {HARNESS[harness]}{partial}"


def sort_key(key):
    harness, model, effort = key
    return (MODELS.index(model) if model in MODELS else len(MODELS), model, EFFORTS.index(effort), harness == "FH")


def read(name):
    with open(HERE / name, newline="") as f:
        return list(csv.DictReader(f))


def contestants():
    groups = defaultdict(dict)
    for r in read("runs.csv"):
        if r["valid"] == "yes":
            groups[(r["harness"], r["model"], r["effort"])][int(r["day"])] = r
    return dict(sorted(groups.items(), key=lambda kv: sort_key(kv[0])))


def cost(r):
    return float(r["cost_eur"] or 0) + float(r["cost_aic"] or 0) * USD_PER_CREDIT * USD_EUR


def parts(day):
    return (1,) if day in SINGLE_PART_DAYS else (1, 2)


def possible(rows):
    return sum(len(parts(int(r["day"]))) for r in rows)


def solved(rows):
    return sum((r["part1_correct"] == "yes") + (r["part2_correct"] == "yes") for r in rows)


def tokens(days):
    return {field: sum(int(r[field] or 0) for r in days.values()) for _, field, _ in TOKENS}


def tokens_chart(groups):
    labels = [label(k, len(d)) for k, d in groups.items()]
    data = []
    for (key, days), lab in zip(groups.items(), labels):
        t = tokens(days)
        for rank, (kind, field, _) in enumerate(TOKENS):
            data.append({"label": lab, "family": family(key[1]), "kind": kind, "rank": rank, "tokens": t[field]})
    shows = [alt.param(name=f"show_{f}", value=True, bind=alt.binding_checkbox(name=f"Show {k.lower()} tokens ")) for k, f, _ in TOKENS]
    pick = alt.param(name="family_pick", value="All hosted", bind=alt.binding_select(options=["All hosted", "Claude", "GPT", "Gemini", "MAI", "Qwen"], name="Tokens chart family "))
    keep = " && ".join(f"(datum.kind != '{k}' || show_{f})" for k, f, _ in TOKENS)
    flt = f"{keep} && (family_pick == 'All hosted' ? datum.family != 'Qwen' : datum.family == family_pick)"
    base = alt.Chart(alt.Data(values=data)).transform_filter(flt)
    y = y_axis(labels)
    bars = base.mark_bar().encode(
        y=y,
        x=alt.X("tokens:Q", stack="zero", title="Tokens, all days"),
        color=alt.Color("kind:N", scale=alt.Scale(domain=[k for k, _, _ in TOKENS], range=[c for *_, c in TOKENS]), legend=alt.Legend(title=None, orient="top")),
        order=alt.Order("rank:Q"),
        tooltip=["label:N", "kind:N", alt.Tooltip("tokens:Q", format=",")],
    )
    totals = base.transform_aggregate(total="sum(tokens)", groupby=["label"]).mark_text(align="left", dx=4).encode(
        y=y, x="total:Q", text=alt.Text("total:Q", format=".3s"))
    return alt.layer(bars, totals).add_params(pick, *shows).properties(
        width=560, height=22 * len(labels), title="Tokens burned per contestant")


def matchups(groups):
    out = []
    for (harness, model, effort), days in groups.items():
        if harness == "FH" or family(model) == "Qwen" or ("FH", model, effort) not in groups:
            continue
        free = groups[("FH", model, effort)]
        common = sorted(days.keys() & free.keys())
        vendor_rows = [days[d] for d in common]
        free_rows = [free[d] for d in common]
        vendor_cost, free_cost = sum(map(cost, vendor_rows)), sum(map(cost, free_rows))
        if not common or vendor_cost <= 0 or free_cost <= 0:
            continue
        out.append({
            "key": (harness, model, effort), "label": f"{model_name(model)}{effort_name(effort)}", "harness": HARNESS[harness],
            "vendor": vendor_cost, "freehand": free_cost, "pct": (free_cost / vendor_cost - 1) * 100,
            "vendor_parts": f"{solved(vendor_rows)}/{possible(vendor_rows)}", "free_parts": f"{solved(free_rows)}/{possible(free_rows)}",
        })
    return out


def cost_chart(pairs):
    labels = [p["label"] for p in pairs]
    wide = [{"label": p["label"], "lo": min(p["vendor"], p["freehand"]), "hi": max(p["vendor"], p["freehand"]),
             "pct": f"{p['pct']:+.0f}%"} for p in pairs]
    long = []
    for p in pairs:
        long.append({"label": p["label"], "source": "Vendor harness", "harness": p["harness"], "cost": p["vendor"], "parts": p["vendor_parts"]})
        long.append({"label": p["label"], "source": "FreeHand", "harness": "FreeHand", "cost": p["freehand"], "parts": p["free_parts"]})
    scale = alt.Scale(type="log")
    y = y_axis(labels)
    rule = alt.Chart(alt.Data(values=wide)).mark_rule(color="#b4b4b4", strokeWidth=2).encode(
        y=y, x=alt.X("lo:Q", scale=scale, title="EUR over the days both ran (log scale)"), x2="hi:Q")
    dots = alt.Chart(alt.Data(values=long)).mark_point(filled=True, size=90).encode(
        y=y, x=alt.X("cost:Q", scale=scale),
        color=alt.Color("source:N", scale=alt.Scale(domain=["Vendor harness", "FreeHand"], range=["#8a8a8a", "#257de0"]),
                        legend=alt.Legend(title=None, orient="top")),
        tooltip=["label:N", "harness:N", alt.Tooltip("cost:Q", format=".2f", title="EUR"), "parts:N"])
    pct = alt.Chart(alt.Data(values=wide)).mark_text(align="left", dx=9).encode(
        y=y, x=alt.X("hi:Q", scale=scale), text="pct:N")
    return alt.layer(rule, dots, pct).properties(width=560, height=22 * len(labels), title="Cost, FreeHand vs vendor harness")


def cell(day, row):
    if row is None:
        return "Not run", "", "Not run"
    attempts = {p: int(row[f"part{p}_attempts"]) for p in parts(day)}
    ok = {p: row[f"part{p}_correct"] == "yes" for p in parts(day)}
    detail = "; ".join(
        f"Part {'One' if p == 1 else 'Two'}: {attempts[p]} attempt{'' if attempts[p] == 1 else 's'}, {'correct' if ok[p] else 'not solved'}"
        for p in parts(day))
    if not all(ok.values()):
        return "Failed", "x", detail
    if max(attempts.values()) > 1:
        return "Retry", str(max(attempts.values())), detail
    return "First try", "", detail


def misses_chart(groups):
    flawed = []
    for key, days in groups.items():
        cells = {d: cell(d, days.get(d)) for d in range(1, DAYS + 1)}
        if len(days) < DAYS or any(c[0] != "First try" for c in cells.values()):
            flawed.append((key, days, cells))
    flawed.sort(key=lambda f: (solved(f[1].values()), label(f[0], len(f[1]))))
    labels = [f"{label(k, len(d))}, {solved(d.values())}/{possible(d.values())} parts" for k, d, _ in flawed]
    rows = [{"label": lab, "day": day, "status": st, "symbol": sym, "detail": det}
            for lab, (_, _, cells) in zip(labels, flawed) for day, (st, sym, det) in cells.items()]
    base = alt.Chart(alt.Data(values=rows))
    x = alt.X("day:O", title="Day")
    y = y_axis(labels)
    grid = base.mark_rect(stroke="#e5e5e5", strokeWidth=1).encode(
        x=x, y=y, color=alt.Color("status:N", scale=alt.Scale(domain=STATUS, range=STATUS_COLOR), legend=alt.Legend(title=None, orient="top")),
        tooltip=["label:N", "day:O", "status:N", "detail:N"])
    marks = base.mark_text(fontWeight="bold").encode(
        x=x, y=y, text="symbol:N", color=alt.condition(alt.datum.status == "Failed", alt.value("#ffffff"), alt.value("#171717")))
    return alt.layer(grid, marks).properties(width=440, height=20 * len(labels), title="Days with a failure or a retry")


def speed_rows():
    rows = read("speed.csv")
    for r in rows:
        r["tokens_per_second"] = float(r["tokens_per_second"])
    return sorted(rows, key=lambda r: (r["provider"], MODELS.index(r["model"]) if r["model"] in MODELS else len(MODELS)))


def fmt(n):
    return f"{n / 1e6:,.1f}M"


def main():
    CHARTS.mkdir(exist_ok=True)
    groups = contestants()
    pairs = matchups(groups)
    speed = speed_rows()
    charts = {"tokens": tokens_chart(groups), "cost": cost_chart(pairs), "misses": misses_chart(groups)}
    for name, chart in charts.items():
        chart.save(CHARTS / f"{name}.svg")
    alt.vconcat(*charts.values(), spacing=48).resolve_scale(color="independent").properties(title="Advent of Code 2026 results").save(HERE / "report.html")

    hosted = [(k, d) for k, d in groups.items() if family(k[1]) != "Qwen"]
    tok = [tokens(d) for _, d in hosted]
    total = sum(sum(t.values()) for t in tok)
    cache_share = sum(t["cache_read"] for t in tok) / total
    wins = sum(p["freehand"] < p["vendor"] for p in pairs)
    median_pct = statistics.median(p["pct"] for p in pairs)
    complete = [k for k, d in groups.items() if len(d) == DAYS]
    clean = [k for k in complete if all(cell(d, row)[0] == "First try" for d, row in groups[k].items())]
    fast = max(speed, key=lambda r: r["tokens_per_second"])
    slow = min(speed, key=lambda r: r["tokens_per_second"])

    def speed_line(r):
        return f"{model_name(r['model'])} via {r['provider']} at {r['tokens_per_second']:.0f} tokens/s"

    table = "\n".join(
        f"| {model_name(r['model'])} | {r['provider']} | {int(r['responses']):,} | {r['tokens_per_second']:.0f} |" for r in speed)
    md = f"""# Results report

Built from [runs.csv](runs.csv) and [speed.csv](speed.csv) by [report.py](report.py). Hover and filters are in [report.html](report.html).

## Tokens burned

![Tokens burned per contestant](charts/tokens.svg)

- Hosted contestants burned {fmt(total)} tokens, {cache_share:.0%} of them cache reads.
- Toggle token types and the family in report.html.

## Cost: FreeHand vs vendor harness

![Cost, FreeHand vs vendor harness](charts/cost.svg)

- FreeHand is cheaper in {wins} of {len(pairs)} matchups, median {median_pct:+.0f}%.
- Copilot CLI and FreeHand report AI credits (USD 0.01 each, USD 1 = EUR {USD_EUR}). Claude Code and Codex report codeburn list price estimates in EUR. These are two different sources.

## Where it went wrong

![Days with a failure or a retry](charts/misses.svg)

- {len(clean)} of {len(complete)} complete contestants got every part right on the first try. The others are in the chart.
- Retry: a part needed a second or third attempt. Not run: the contestant has fewer than {DAYS} days.

## Generation speed

Output tokens per second, over responses with 500+ output tokens, pooled across effort levels and days.

| Model | Provider | Responses | Tokens/s |
| --- | --- | ---: | ---: |
{table}

- Fastest: {speed_line(fast)}. Slowest: {speed_line(slow)}.
- Claude Code and Codex derive call time from timestamps, so Claude Code may come out up to 15% too fast.
- FreeHand and Copilot CLI log the duration of each call.

## Data notes

- Runs with `valid` set to `no` are left out.
- Input, cache write and cache read don't overlap. Output includes reasoning, which FreeHand doesn't record.
- Gemini, MAI and local models report no cache writes.
- Local Qwen is free, so it stays out of the cost chart and the "All hosted" view.
- Day 12 has only Part One, so it counts as one part in the totals and percentages.
"""
    (HERE / "REPORT.md").write_text(md)
    print(f"charts, report.html and REPORT.md written to {HERE}")


if __name__ == "__main__":
    main()
