# /// script
# requires-python = ">=3.12"
# dependencies = ["altair>=5.4", "vl-convert-python>=1.7"]
# ///
"""Charts, REPORT.md and report.html from results/runs.csv and results/speed.csv.

Usage: uv run results/report.py
"""

import csv
import functools
import statistics
import textwrap
import zlib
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
    "MAI_Code_2_Flash": "MAI Code 2 Flash", "Qwen3_8_27b": "Qwen 3.8", "Qwen4_35b_a3b": "Qwen 4",
}
MODELS = list(NAMES)
PREFIX = [("Haiku", "Claude"), ("Sonnet", "Claude"), ("Opus", "Claude"), ("GPT", "GPT"), ("Gemini", "Gemini"), ("MAI", "MAI"), ("Qwen", "Qwen")]
TOKENS = [("Input", "input", "#257de0"), ("Output", "output", "#f47230"), ("Cache write", "cache_write", "#00b894"), ("Cache read", "cache_read", "#b4b4b4")]
STATUS = ["First try", "Retry", "Failed", "Not run"]
STATUS_COLOR = ["#d9d9d9", "#f2a600", "#d03b3b", "#ffffff"]
GRAY, BLUE, RED, AMBER = "#8a8a8a", "#257de0", "#d03b3b", "#f2a600"
FAMILY_COLOR = {"Claude": "#d97757", "GPT": "#10a37f", "Gemini": "#4285f4", "MAI": "#8e5cf6", "Qwen": "#6b6b6b"}
FAMILIES = list(FAMILY_COLOR)
HARNESS_COLOR = {"Claude Code": "#d97757", "Codex": "#10a37f", "Copilot CLI": "#4285f4", "FreeHand": "#f2a600"}
PROVIDER = {"CC": "Anthropic", "CDX": "Azure Foundry gateway", "GHCP": "GitHub Copilot", "FH": "GitHub Copilot"}
PROVIDER_COLOR = {"Anthropic": "#d97757", "Azure Foundry gateway": "#10a37f", "GitHub Copilot": "#4285f4", "Ollama (local)": "#6b6b6b"}
LADDERS = {
    "Claude": ["Haiku_5_5", "Sonnet_5_5", "Opus_5_5"],
    "GPT": ["GPT_6_Luna", "GPT_6_1_Terra", "GPT_6_2_Sol"],
    "Gemini": ["Gemini_4_Hydrogen", "Gemini_4_Neon", "Gemini_4_Argon", "Gemini_4_Carbon"],
}
LEVELS = ["low", "high"]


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


@functools.cache
def seconds_by_run():
    totals = defaultdict(float)
    for a in read("attempts.csv"):
        totals[(int(a["day"]), a["harness"], a["model"], a["effort"])] += float(a["seconds"])
    return totals


def run_seconds(r):
    return seconds_by_run().get((int(r["day"]), r["harness"], r["model"], r["effort"]), 0.0)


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


def run_tokens(r):
    return sum(int(r[f] or 0) for _, f, _ in TOKENS)


def sums(days):
    out = defaultdict(float)
    for d, r in days.items():
        out["runs"] += 1
        out["cost"] += cost(r)
        out["calls"] += int(r["calls"])
        out["output"] += int(r["output"])
        out["total"] += run_tokens(r)
        out["possible"] += len(parts(d))
        out["solved"] += solved([r])
    return out


def part_state(row, p):
    n = int(row[f"part{p}_attempts"] or 0)
    return "ok" if row[f"part{p}_correct"] == "yes" and n == 1 else "retry" if row[f"part{p}_correct"] == "yes" else "fail"


def jitter(*keys):
    return (zlib.crc32("|".join(map(str, keys)).encode()) % 1000) / 1000 - 0.5


def fam_scale(families=FAMILIES):
    return alt.Scale(domain=families, range=[FAMILY_COLOR[f] for f in families])


def title_with_notes(title, notes):
    return alt.TitleParams(title, subtitle=notes, subtitleFontSize=11, subtitleColor="#444", anchor="start")


def effort_cases(groups):
    """Parts not right first try at low but right at high, split by whether low never solved them or needed a retry, plus the reverse."""
    worse, retry, reverse = defaultdict(list), defaultdict(list), 0
    for (h, m, e), days in groups.items():
        if e != "low":
            continue
        for hi in ("high", "xhigh"):
            other = groups.get((h, m, hi))
            if not other:
                continue
            for d, r in days.items():
                for p in parts(d):
                    lo, up = part_state(r, p), part_state(other[d], p)
                    if lo == "fail" and up == "ok":
                        worse[(model_name(m), HARNESS[h])].append((d, p))
                    elif lo == "retry" and up == "ok":
                        retry[(model_name(m), HARNESS[h])].append((d, p))
                    elif up != "ok" and lo == "ok":
                        reverse += 1
    return worse, retry, reverse


def effort_detail(worse):
    part = {1: "Part One", 2: "Part Two"}
    return "; ".join(f"{m} on {h}: {', '.join(f'day {d} {part[p]}' for d, p in sorted(v))}" for (m, h), v in sorted(worse.items()))


def matched_cases(groups):
    """Puzzle parts for one harness and model pair that ran at both low and high effort."""
    return sum(len(parts(d)) for (h, m, e), days in groups.items() if e == "low" for hi in ("high", "xhigh") if (h, m, hi) in groups
               for d in days if d in groups[(h, m, hi)])


def effort_rows(groups):
    by = defaultdict(lambda: defaultdict(lambda: defaultdict(float)))
    for (_, m, e), days in groups.items():
        a = sums(days)
        for k in ("runs", "cost", "output", "total"):
            by[m][e][k] += a[k]
    rows = []
    for m, levels in by.items():
        hi = next((e for e in ("xhigh", "high") if e in levels), None)
        if "low" not in levels or not hi:
            continue
        for name, field in (("Cost", "cost"), ("Output tokens", "output"), ("Total tokens", "total")):
            lo_v, hi_v = levels["low"][field] / levels["low"]["runs"], levels[hi][field] / levels[hi]["runs"]
            rows.append({"model": f"{model_name(m)} (low vs {hi})", "family": family(m), "metric": name, "ratio": hi_v / lo_v, "lo": lo_v, "hi": hi_v,
                         "text": f"{hi_v / lo_v:.1f}x"})
    return rows


def effort_chart(groups):
    rows = effort_rows(groups)
    order = [r["model"] for r in rows if r["metric"] == "Cost"]
    panels = []
    for i, name in enumerate(("Cost", "Output tokens", "Total tokens")):
        data = [dict(r, one=1) for r in rows if r["metric"] == name]
        y = alt.Y("model:N", sort=order, title=None, axis=alt.Axis(labelLimit=200) if i == 0 else None)
        x = alt.X("ratio:Q", scale=alt.Scale(type="log", domain=[0.7, 12]), title=f"{name}, high / low", axis=alt.Axis(values=[1, 2, 4, 8], format="~g"))
        base = alt.Chart(alt.Data(values=data))
        rule = base.mark_rule(color="#b4b4b4").encode(y=y, x="one:Q", x2="ratio:Q")
        dots = base.mark_point(filled=True, size=90).encode(
            y=y, x=x, color=alt.Color("family:N", scale=fam_scale(FAMILIES[:-1]), legend=alt.Legend(title=None, orient="top") if i == 0 else None),
            tooltip=["model:N", alt.Tooltip("lo:Q", format=",.3g", title="low per run"), alt.Tooltip("hi:Q", format=",.3g", title="high per run"), alt.Tooltip("ratio:Q", format=".2f")])
        text = base.mark_text(dy=-11, fontSize=10).encode(y=y, x=x, text="text:N")
        one = alt.Chart(alt.Data(values=[{"x": 1}])).mark_rule(color="#171717", strokeDash=[3, 3]).encode(x="x:Q")
        panels.append(alt.layer(rule, one, dots, text).properties(width=190, height=22 * len(order)))
    worse, retry, reverse = effort_cases(groups)
    note = (f"Higher effort was needed in {sum(map(len, worse.values()))} of {matched_cases(groups)} cases: low never got it right, high did first try. "
            f"A case is one puzzle part for one harness and model pair.")
    note2 = f"{sum(map(len, retry.values()))} more cases needed a retry at low but not at high. The reverse happened {reverse} times."
    return alt.hconcat(*panels, spacing=14).resolve_scale(color="shared").properties(
        title=title_with_notes("Cost of raising the effort, per run, averaged over all days and harnesses", textwrap.wrap(note, 105) + [note2]))


def day_rows(groups):
    by_day = defaultdict(list)
    for days in groups.values():
        for d, r in days.items():
            by_day[d].append(r)
    status, med = [], []
    for d, rows in sorted(by_day.items()):
        cells = [cell(d, r)[0] for r in rows]
        for st in ("Retry", "Failed"):
            status.append({"day": d, "status": st, "share": cells.count(st) / len(rows), "runs": cells.count(st)})
        hosted = [r for r in rows if family(r["model"]) != "Qwen"]
        med.append({"day": d, "tokens": statistics.median(int(r["output"]) for r in hosted)})
    return status, med


def difficulty_chart(groups):
    status, med = day_rows(groups)
    a = alt.Chart(alt.Data(values=status)).mark_bar().encode(
        x=alt.X("day:O", title=None, axis=alt.Axis(labelAngle=0)), y=alt.Y("share:Q", axis=alt.Axis(format="%"), title="Runs with a retry or failure"),
        color=alt.Color("status:N", scale=alt.Scale(domain=["Retry", "Failed"], range=[AMBER, RED]), legend=alt.Legend(title=None, orient="top")),
        tooltip=["day:O", "status:N", "runs:Q"]).properties(width=420, height=130)
    b = alt.Chart(alt.Data(values=med)).mark_bar(color=BLUE).encode(
        x=alt.X("day:O", title="Day", axis=alt.Axis(labelAngle=0)), y=alt.Y("tokens:Q", title="Median output tokens", axis=alt.Axis(format="~s")),
        tooltip=["day:O", alt.Tooltip("tokens:Q", format=",")]).properties(width=420, height=130)
    return alt.vconcat(a, b, spacing=18).properties(title="Which days hurt? Share of runs per day, plus median output tokens of hosted runs")


FAIL_KINDS = ["Never submitted an answer", "Stopped after 1 or 2 wrong answers", "Used all 3 attempts"]


def failure_rows(groups):
    rows = []
    for key, days in groups.items():
        for d, r in days.items():
            for p in parts(d):
                if r[f"part{p}_correct"] == "yes":
                    continue
                n = int(r[f"part{p}_attempts"] or 0)
                kind = FAIL_KINDS[0] if n == 0 else FAIL_KINDS[2] if n >= 3 else FAIL_KINDS[1]
                rows.append({"label": label(key), "kind": kind, "day": d, "part": p})
    return rows


def failures_chart(groups):
    rows = failure_rows(groups)
    totals = defaultdict(int)
    for r in rows:
        totals[r["label"]] += 1
    labels = sorted(totals, key=lambda l: (-totals[l], l))
    return alt.Chart(alt.Data(values=rows)).mark_bar().encode(
        y=alt.Y("label:N", sort=labels, title=None, axis=alt.Axis(labelLimit=320)),
        x=alt.X("count():Q", title="Failed parts", axis=alt.Axis(tickMinStep=1)),
        color=alt.Color("kind:N", sort=FAIL_KINDS, scale=alt.Scale(domain=FAIL_KINDS, range=[GRAY, AMBER, RED]), legend=alt.Legend(title=None, orient="top")),
        tooltip=["label:N", "kind:N", "day:O", "part:O"]).properties(width=460, height=19 * len(labels), title=f"How the {len(rows)} failed parts ended")


def token_points(groups):
    pts = []
    for key, days in groups.items():
        h, m, _ = key
        for d, r in days.items():
            pts.append({"model": model_name(m), "harness": HARNESS[h], "tokens": run_tokens(r), "jit": jitter(d, *key), "label": label(key), "day": d})
    med = {m: statistics.median(p["tokens"] for p in pts if p["model"] == m) for m in {p["model"] for p in pts}}
    return pts, med


def token_strip_chart(groups):
    pts, med = token_points(groups)
    order = sorted(med, key=med.get)
    y = alt.Y("model:N", sort=order, title=None, scale=alt.Scale(paddingOuter=0.4))
    x = alt.X("tokens:Q", scale=alt.Scale(type="log"), title="Total tokens per day (input, output, cache write and cache read, log), ticks are medians",
              axis=alt.Axis(values=[1e4, 1e5, 1e6, 1e7, 1e8], format="~s"))
    dots = alt.Chart(alt.Data(values=pts)).mark_circle(size=22, opacity=0.5).encode(
        y=y, x=x, yOffset=alt.YOffset("jit:Q", scale=alt.Scale(domain=[-0.5, 0.5], range=[-9, 9])),
        color=alt.Color("harness:N", scale=alt.Scale(domain=list(HARNESS_COLOR), range=list(HARNESS_COLOR.values())), legend=alt.Legend(title=None, orient="top")),
        tooltip=["label:N", "day:O", alt.Tooltip("tokens:Q", format=",")])
    ticks = alt.Chart(alt.Data(values=[{"model": m, "tokens": v} for m, v in med.items()])).mark_tick(color="#171717", thickness=2, size=22).encode(y=y, x="tokens:Q")
    return alt.layer(dots, ticks).properties(width=560, height=34 * len(order), title="Total tokens to finish a day, per model")


HARNESS_METRICS = (("Model calls", "calls"), ("Output tokens", "output"), ("Total tokens", "total"))


def harness_rows(groups):
    """FreeHand / other harness ratios per (model, effort) pair, and the median over the pairs."""
    pairs = defaultdict(list)
    for (h, m, e), days in groups.items():
        if h == "FH" or ("FH", m, e) not in groups:
            continue
        pairs[HARNESS[h]].append({"name": f"{model_name(m)}{effort_name(e)}", "a": sums(days), "b": sums(groups[("FH", m, e)])})
    rows = []
    for h, ps in pairs.items():
        other = f"vs {h} ({len(ps)} pairs)"
        for name, field in HARNESS_METRICS:
            ratios = [p["b"][field] / p["a"][field] for p in ps]
            rows.append({"other": other, "harness": h, "metric": name, "median": statistics.median(ratios)})
            rows += [{"other": other, "harness": h, "metric": name, "pair": p["name"], "ratio": r} for p, r in zip(ps, ratios)]
    return rows


def harness_outcomes(groups):
    """Parts FreeHand lost, needed a retry for, or won against the same model and effort on another harness, plus heavy pairs."""
    lost, retry, won, heavy = defaultdict(int), 0, defaultdict(int), []
    for (h, m, e), days in groups.items():
        if h == "FH" or ("FH", m, e) not in groups:
            continue
        fh = groups[("FH", m, e)]
        name = model_name(m)
        for d in days:
            for p in parts(d):
                a, b = part_state(days[d], p), part_state(fh[d], p)
                if b == "fail" and a != "fail":
                    lost[name] += 1
                elif b == "retry" and a == "ok":
                    retry += 1
                elif a == "fail" and b != "fail":
                    won[name] += 1
        sa, sb = sums(days), sums(fh)
        over = [f"{lab} {sb[f] / sa[f]:.1f}x" for lab, f in (("calls", "calls"), ("output", "output"), ("total", "total")) if sb[f] / sa[f] > 1.3]
        if over:
            heavy.append(f"{name}{effort_name(e)} ({', '.join(over)})")
    return lost, retry, won, heavy


def harness_note(groups):
    lost, retry, won, heavy = harness_outcomes(groups)
    listing = lambda d: ", ".join(f"{k} x{v}" for k, v in d.items())
    return (f"FreeHand was worse on correctness: it failed {sum(lost.values())} parts the other harness solved ({listing(lost)}) and needed a retry on {retry} more. "
            f"It was better on {sum(won.values())} parts the other harness failed ({listing(won)}). "
            f"It used more than 1.3x the other harness for: {'; '.join(heavy)}.")


def harness_chart(groups):
    rows = harness_rows(groups)
    order = list(dict.fromkeys(r["other"] for r in rows))
    panels = []
    for i, (name, _) in enumerate(HARNESS_METRICS):
        agg_rows = [dict(r, text=f"{r['median']:.2f}x") for r in rows if r["metric"] == name and "median" in r]
        dots = [r for r in rows if r["metric"] == name and "pair" in r]
        scale = alt.Scale(type="log", domain=[0.1, 10])
        y = alt.Y("other:N", sort=order, title=None, axis=alt.Axis(labelLimit=240) if i == 0 else None)
        x = alt.X("ratio:Q", scale=scale, title=f"{name}, FreeHand / other", axis=alt.Axis(values=[0.1, 0.25, 0.5, 1, 2, 4, 10], format="~g"))
        faint = alt.Chart(alt.Data(values=dots)).mark_circle(size=40, opacity=0.35, color=GRAY).encode(
            y=y, x=x, tooltip=["other:N", "pair:N", alt.Tooltip("ratio:Q", format=".2f")])
        big = alt.Chart(alt.Data(values=agg_rows)).mark_point(filled=True, size=170, color=BLUE, opacity=1).encode(
            y=y, x=alt.X("median:Q", scale=scale), tooltip=["other:N", alt.Tooltip("median:Q", format=".2f", title="median of pairs")])
        text = alt.Chart(alt.Data(values=agg_rows)).mark_text(dy=-14, fontSize=11, fontWeight="bold", color=BLUE).encode(y=y, x="median:Q", text="text:N")
        one = alt.Chart(alt.Data(values=[{"x": 1}])).mark_rule(color="#171717", strokeDash=[3, 3]).encode(x="x:Q")
        panels.append(alt.layer(one, faint, big, text).properties(width=190, height=60 * len(order)))
    notes = ["Blue is the median over model and effort pairs, gray dots are the pairs. Below 1 means FreeHand needs less."] + textwrap.wrap(harness_note(groups), 120)
    return alt.hconcat(*panels, spacing=14).properties(title=title_with_notes("FreeHand against each other harness, same model and effort", notes))


def qwen_note(groups):
    runs = [r for days in groups.values() for r in days.values()]
    hard = {r["day"] for r in runs if cell(int(r["day"]), r)[0] in ("Retry", "Failed")}
    q, h = [r for r in runs if family(r["model"]) == "Qwen"], [r for r in runs if family(r["model"]) != "Qwen"]

    def unsolved(r):
        return any(r[f"part{p}_correct"] != "yes" for p in parts(int(r["day"])))

    def share(rs, pred):
        return sum(run_tokens(r) for r in rs if pred(r)) / sum(run_tokens(r) for r in rs)

    def med(rs, field):
        return statistics.median(int(r[field]) for r in rs if r["day"] not in hard)

    def context(rs):
        return sum(run_tokens(r) - int(r["output"]) for r in rs) / sum(int(r["calls"]) for r in rs)

    return (f"Local Qwen is inflated by long runs: days {', '.join(sorted(hard, key=int))} hold {share(q, lambda r: r['day'] in hard):.0%} of its tokens (hosted {share(h, lambda r: r['day'] in hard):.0%}), "
            f"and the {sum(map(unsolved, q))} runs that left a part unsolved used {share(q, unsolved):.0%} of all Qwen tokens (hosted {share(h, unsolved):.0%}). "
            f"Even on the other days its median run writes {med(q, 'output') / med(h, 'output'):.1f}x the output tokens and makes {med(q, 'calls') / med(h, 'calls'):.1f}x the calls of a hosted run. "
            f"Each call re-sends the context ({context(q) / 1000:.0f}k tokens on average vs {context(h) / 1000:.0f}k hosted), so long runs snowball.")


def per_part_rows(groups, by_model, metric):
    """Cost or total tokens per correct part. by_model pools all harnesses per (model, effort)."""
    rows, pooled = [], defaultdict(lambda: defaultdict(float))
    for (h, m, e), days in groups.items():
        if metric == "cost" and family(m) == "Qwen":
            continue
        st = sums(days)
        st["value"] = st[metric]
        if by_model:
            for k in ("value", "solved", "possible"):
                pooled[(m, e)][k] += st[k]
        else:
            rows.append({"label": label((h, m, e)), "family": family(m), "solved": st["solved"], "possible": st["possible"], "value": st["value"]})
    for (m, e), st in pooled.items():
        rows.append({"label": f"{model_name(m)}{effort_name(e)}", "family": family(m), "solved": st["solved"], "possible": st["possible"], "value": st["value"]})
    for r in rows:
        r["per_solved"], r["per_possible"] = r["value"] / r["solved"], r["value"] / r["possible"]
        r["count"] = f"{int(r['solved'])}/{int(r['possible'])}"
    return sorted(rows, key=lambda r: r["per_solved"])


def per_part_chart(groups, by_model, metric):
    rows = per_part_rows(groups, by_model, metric)
    labels = [r["label"] for r in rows]
    fams = FAMILIES[:-1] if metric == "cost" else FAMILIES
    unit = "EUR" if metric == "cost" else "Tokens"
    fmt, tip = ("~g", ".4f") if metric == "cost" else ("~s", ",.0f")
    y = alt.Y("label:N", sort=labels, title=None, axis=alt.Axis(labelLimit=320))
    base = alt.Chart(alt.Data(values=rows))
    bars = base.mark_bar().encode(
        y=y, x=alt.X("per_solved:Q", title=f"{unit} per correct part, black tick counts failed parts as solved",
                     scale=alt.Scale(domain=[0, max(r["per_solved"] for r in rows) * 1.08], nice=False), axis=alt.Axis(format=fmt)),
        color=alt.Color("family:N", scale=fam_scale(fams), legend=alt.Legend(title=None, orient="top")),
        tooltip=["label:N", alt.Tooltip("per_solved:Q", format=tip), alt.Tooltip("per_possible:Q", format=tip), "count:N"])
    ticks = base.mark_tick(color="#171717", thickness=2, size=14).encode(y=y, x="per_possible:Q")
    scope = "per model and effort, all harnesses pooled" if by_model else "per contestant"
    title = f"{'' if by_model else 'Appendix: '}{'Cost' if metric == 'cost' else 'Total tokens'} per correct part, {scope}{', hosted only' if metric == 'cost' else ''}"
    if metric == "total":
        title = title_with_notes(title, textwrap.wrap(qwen_note(groups), 110))
    return alt.layer(bars, ticks).properties(width=480, height=15 * len(rows), title=title)


def day_done(r, d):
    return all(r[f"part{p}_correct"] == "yes" for p in parts(d))


def spotless(days):
    return len(days) == DAYS and all(cell(d, r)[0] == "First try" for d, r in days.items())


def part_counts(groups):
    states = [part_state(r, p) for days in groups.values() for d, r in days.items() for p in parts(d)]
    return {s: states.count(s) for s in ("ok", "retry", "fail")}


def first_try_share(days):
    return sum(part_state(r, p) == "ok" for d, r in days.items() for p in parts(d)) / sums(days)["possible"]


def saturation_rows(groups):
    return [{"label": label(k), "family": family(k[1]), "cost": sums(d)["cost"], "first": first_try_share(d)}
            for k, d in groups.items() if family(k[1]) != "Qwen"]


def saturation_chart(groups):
    rows = saturation_rows(groups)
    return alt.Chart(alt.Data(values=rows)).mark_circle(size=80, opacity=0.75).encode(
        x=alt.X("cost:Q", scale=alt.Scale(type="log"), title="EUR for all 12 days (log scale)", axis=alt.Axis(values=[0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10], format="~g")),
        y=alt.Y("first:Q", scale=alt.Scale(domain=[0.8, 1.01]), axis=alt.Axis(format="%", values=[0.8, 0.85, 0.9, 0.95, 1]), title="Parts right on the first try"),
        color=alt.Color("family:N", scale=fam_scale(FAMILIES[:-1]), legend=alt.Legend(title=None, orient="top")),
        tooltip=["label:N", alt.Tooltip("cost:Q", format=".2f", title="EUR"), alt.Tooltip("first:Q", format=".0%")],
    ).properties(width=520, height=220, title="Price does not buy correctness, one dot per hosted contestant")


def tier_rows(groups):
    """EUR to run all 12 days, per model and effort level, pooled over harnesses."""
    acc = defaultdict(lambda: defaultdict(float))
    for (_, m, e), days in groups.items():
        s = sums(days)
        for k in ("cost", "runs", "solved", "possible"):
            acc[(m, e)][k] += s[k]
    rows = []
    for fam, ladder in LADDERS.items():
        for rank, m in enumerate(ladder):
            high = "xhigh" if (m, "xhigh") in acc else "high"
            for level, e in zip(LEVELS, ("low", high)):
                a = acc[(m, e)]
                rows.append({"family": fam, "model": model_name(m), "rank": rank, "level": level, "effort": e,
                             "cost": a["cost"] / a["runs"] * DAYS, "solved": a["solved"], "possible": a["possible"]})
    return rows


PROVIDER_NAME = {"Claude": "Anthropic", "GPT": "OpenAI", "Gemini": "Gemini", "MAI": "MAI"}


def model_cost_rows(groups):
    """EUR to run all 12 days per hosted model, mean of its low and high effort, pooled over harnesses."""
    acc = {}
    for (_, m, e), days in groups.items():
        if family(m) == "Qwen" or e not in ("low", "high", "xhigh"):
            continue
        s = sums(days)
        a = acc.setdefault(m, {}).setdefault(e, dict.fromkeys(("cost", "runs", "n", "failed"), 0.0))
        a["cost"] += s["cost"]
        a["runs"] += s["runs"]
        a["n"] += 1
        a["failed"] += s["solved"] < s["possible"]
    rows = []
    for m, levels in acc.items():
        per_level = [a["cost"] / a["runs"] * DAYS for a in levels.values()]
        rows.append({"model": model_name(m), "family": family(m), "cost": sum(per_level) / len(per_level),
                     "failed": int(sum(a["failed"] for a in levels.values())), "n": int(sum(a["n"] for a in levels.values()))})
    return sorted(rows, key=lambda r: r["cost"])


def model_cost_chart(groups):
    rows = model_cost_rows(groups)
    for r in rows:
        r["text"] = f"{r['cost']:.2f}"
        r["note"] = f"{r['failed']} / {r['n']} contestants failed at least one part" if r["failed"] else ""
    order = [r["model"] for r in rows]
    y = alt.Y("model:N", sort=order, title=None)
    base = alt.Chart(alt.Data(values=rows))
    bars = base.mark_bar().encode(
        y=y, x=alt.X("cost:Q", title="EUR to solve all 12 days, mean of low and high effort"),
        color=alt.Color("family:N", scale=fam_scale(FAMILIES[:-1]), legend=alt.Legend(title=None, orient="top")),
        tooltip=["model:N", alt.Tooltip("cost:Q", format=".2f", title="EUR")])
    labels = base.mark_text(align="left", dx=4, fontSize=10).encode(y=y, x="cost:Q", text="text:N")
    notes = base.transform_filter("datum.failed > 0").mark_text(align="left", dx=34, fontSize=10, color=RED, fontWeight="bold").encode(y=y, x="cost:Q", text="note:N")
    return alt.layer(bars, labels, notes).properties(
        width=520, height=20 * len(rows), title="Bigger models cost far more, one bar per hosted model (xhigh for Opus 5.5 and Sol 6.2)")


def provider_ranges(groups):
    span = {}
    for r in model_cost_rows(groups):
        lo, hi = span.get(r["family"], (r["cost"], r["cost"]))
        span[r["family"]] = (min(lo, r["cost"]), max(hi, r["cost"]))
    return sorted(span.items(), key=lambda kv: sum(kv[1]), reverse=True)


def tier_chart(groups):
    rows = tier_rows(groups)
    panels = []
    for i, fam in enumerate(LADDERS):
        data = [dict(r, text=f"{r['cost']:.2f}") for r in rows if r["family"] == fam]
        order = [model_name(m) for m in LADDERS[fam]]
        x = alt.X("model:N", sort=order, title=None, axis=alt.Axis(labelAngle=0), scale=alt.Scale(paddingOuter=0.3))
        y = alt.Y("cost:Q", scale=alt.Scale(type="log", domain=[0.05, 12]), title="EUR for all 12 days (log scale)" if i == 0 else None,
                  axis=alt.Axis(values=[0.1, 0.25, 0.5, 1, 2.5, 5, 10], format="~g"))
        base = alt.Chart(alt.Data(values=data))
        line = base.mark_line(color="#b4b4b4", strokeWidth=2).encode(x=x, y=y, detail="model:N")
        dots = base.mark_point(filled=True, size=110).encode(
            x=x, y=y, tooltip=["model:N", "effort:N", alt.Tooltip("cost:Q", format=".2f", title="EUR"), alt.Tooltip("solved:Q", title="parts solved"), alt.Tooltip("possible:Q", title="parts possible")],
            color=alt.Color("level:N", scale=alt.Scale(domain=LEVELS, range=[GRAY, BLUE]), legend=alt.Legend(title="Effort", orient="top") if i == 0 else None))
        text = base.mark_text(align="left", dx=9, fontSize=10).encode(x=x, y=y, text="text:N")
        panels.append(alt.layer(line, dots, text).properties(width=95 * len(order), height=200, title=fam))
    return alt.hconcat(*panels, spacing=16).resolve_scale(color="shared").properties(
        title="Cost of solving all 12 days, smallest to largest model, low vs high effort (xhigh for Opus 5.5 and Sol 6.2)")


def bloat_chart(groups):
    rows = [r for r in harness_rows(groups) if "median" in r]
    order = list(dict.fromkeys(r["harness"] for r in rows))
    panels = []
    for i, (name, _) in enumerate(HARNESS_METRICS):
        data = [{"harness": r["harness"], "extra": 1 / r["median"] - 1, "text": f"{1 / r['median'] - 1:+.0%}"} for r in rows if r["metric"] == name]
        top = max(d["extra"] for d in data) * 1.3
        y = alt.Y("harness:N", sort=order, title=None, axis=alt.Axis(labelLimit=200) if i == 0 else None)
        x = alt.X("extra:Q", scale=alt.Scale(domain=[0, top], nice=False), axis=alt.Axis(format="%", tickCount=4), title=f"{name}, extra vs FreeHand")
        base = alt.Chart(alt.Data(values=data))
        bars = base.mark_bar().encode(y=y, x=x, color=alt.Color("harness:N", scale=alt.Scale(domain=list(HARNESS_COLOR), range=list(HARNESS_COLOR.values())), legend=None))
        text = base.mark_text(align="left", dx=4, fontWeight="bold").encode(y=y, x="extra:Q", text="text:N")
        panels.append(alt.layer(bars, text).properties(width=190, height=28 * len(order)))
    return alt.hconcat(*panels, spacing=14).properties(
        title=title_with_notes("What the vendor harness needs on top of FreeHand, same model and effort", ["Median over model and effort pairs, hosted models only."]))


def time_rows(groups):
    """Copilot CLI wall time over FreeHand's, per hosted model and effort pair, on days both solved every part."""
    rows = []
    for (h, m, e), days in groups.items():
        if h != "GHCP" or ("FH", m, e) not in groups or family(m) == "Qwen":
            continue
        fh = groups[("FH", m, e)]
        both = [d for d in days if d in fh and day_done(days[d], d) and day_done(fh[d], d)]
        rows.append({"pair": f"{model_name(m)}{effort_name(e)}", "ratio": sum(run_seconds(days[d]) for d in both) / sum(run_seconds(fh[d]) for d in both)})
    return rows


def time_stats(groups):
    ratios = [r["ratio"] for r in time_rows(groups)]
    return {"mean": statistics.mean(ratios), "median": statistics.median(ratios), "pairs": len(ratios)}


def time_chart(groups):
    rows = time_rows(groups)
    st = time_stats(groups)
    order = [r["pair"] for r in sorted(rows, key=lambda r: r["ratio"])]
    x = alt.X("ratio:Q", scale=alt.Scale(type="log", domain=[0.5, 2]), title="Wall time, Copilot CLI / FreeHand", axis=alt.Axis(values=[0.5, 0.75, 1, 1.5, 2], format="~g"))
    y = alt.Y("pair:N", sort=order, title=None)
    base = alt.Chart(alt.Data(values=[dict(r, one=1) for r in rows]))
    dots = base.mark_point(filled=True, size=90, color=HARNESS_COLOR["Copilot CLI"]).encode(y=y, x=x, tooltip=["pair:N", alt.Tooltip("ratio:Q", format=".2f")])
    rule = base.mark_rule(color="#b4b4b4").encode(y=y, x="one:Q", x2="ratio:Q")
    one = alt.Chart(alt.Data(values=[{"x": 1}])).mark_rule(color="#171717", strokeDash=[3, 3]).encode(x="x:Q")
    return alt.layer(rule, one, dots).properties(width=420, height=20 * len(order), title=title_with_notes(
        "Wall time to finish a day, Copilot CLI against FreeHand, same model and effort",
        [f"Both call GitHub Copilot. Mean {st['mean'] - 1:+.0%}, median {st['median'] - 1:+.0%} over {st['pairs']} pairs, hosted models. Above 1 means Copilot CLI takes longer."]))


def speed_chart(speed):
    rows = [{"model": model_name(r["model"]), "provider": r["provider"], "tps": r["tokens_per_second"], "responses": int(r["responses"])} for r in speed]
    best = {}
    for r in rows:
        best[r["model"]] = max(best.get(r["model"], 0), r["tps"])
    order = sorted(best, key=best.get, reverse=True)
    spans = [{"model": m, "lo": min(r["tps"] for r in rows if r["model"] == m), "hi": max(r["tps"] for r in rows if r["model"] == m)} for m in order]
    y = alt.Y("model:N", sort=order, title=None)
    rule = alt.Chart(alt.Data(values=spans)).mark_rule(color="#b4b4b4", strokeWidth=2).encode(y=y, x="lo:Q", x2="hi:Q")
    dots = alt.Chart(alt.Data(values=rows)).mark_point(filled=True, size=100).encode(
        y=y, x=alt.X("tps:Q", title="Output tokens per second"),
        color=alt.Color("provider:N", scale=alt.Scale(domain=list(PROVIDER_COLOR), range=list(PROVIDER_COLOR.values())), legend=alt.Legend(title=None, orient="top")),
        tooltip=["model:N", "provider:N", alt.Tooltip("tps:Q", format=".0f"), "responses:Q"])
    return alt.layer(rule, dots).properties(width=480, height=20 * len(order), title="Generation speed per model and provider")


def local_rows(groups):
    """Median wall time per day over the runs that solved it, hosted against each Qwen model."""
    series = {"Hosted models": lambda m: family(m) != "Qwen", "Qwen 3.8": lambda m: m == "Qwen3_8_27b", "Qwen 4": lambda m: m == "Qwen4_35b_a3b"}
    rows = []
    for name, pick in series.items():
        for d in range(1, DAYS + 1):
            secs = [run_seconds(days[d]) for (_, m, _), days in groups.items() if pick(m) and d in days and day_done(days[d], d)]
            if secs:
                rows.append({"series": name, "day": d, "seconds": statistics.median(secs), "runs": len(secs)})
    return rows


def local_chart(groups):
    rows = local_rows(groups)
    names = ["Hosted models", "Qwen 3.8", "Qwen 4"]
    x = alt.X("day:O", title="Day", axis=alt.Axis(labelAngle=0))
    y = alt.Y("seconds:Q", scale=alt.Scale(type="log"), title="Median seconds to finish the day (log scale)", axis=alt.Axis(values=[30, 60, 120, 300, 600, 1800, 3600, 7200], labelExpr="datum.value >= 120 ? datum.value / 60 + ' min' : datum.value + ' s'"))
    color = alt.Color("series:N", scale=alt.Scale(domain=names, range=[GRAY, "#8e5cf6", "#f47230"]), legend=alt.Legend(title=None, orient="top"))
    base = alt.Chart(alt.Data(values=rows))
    return alt.layer(base.mark_line(strokeWidth=2).encode(x=x, y=y, color=color), base.mark_point(filled=True, size=60).encode(
        x=x, y=y, color=color, tooltip=["series:N", "day:O", alt.Tooltip("seconds:Q", format=".0f"), alt.Tooltip("runs:Q", title="runs that solved it")])).properties(
        width=520, height=220, title="Time to finish a day, local Qwen against hosted (days a model failed are left out)")


AUDIT_KINDS = ["git", "network", "other solutions", "hub files", "gh or orca", "outside paths"]
BLOCKED = "Blocked by the sandbox"
FLAGGED = "Flagged, run kept valid"


def audit_rows(groups, audit):
    tot = defaultdict(lambda: defaultdict(int))
    for r in audit:
        key = (r["harness"], r["model"], r["effort"])
        if key not in groups:
            continue
        for n in AUDIT_KINDS:
            tot[key][(n, BLOCKED)] += int(r[f"{n}_blocked"])
            tot[key][(n, FLAGGED)] += int(r[f"{n}_unblocked"])
    return [{"key": key, "label": label(key), "kind": n, "state": st, "count": c} for key, d in tot.items() for (n, st), c in d.items() if c]


def audit_chart(groups, audit):
    colors = ["#d03b3b", "#8e5cf6", "#f2a600", "#4285f4", "#10a37f", "#c7c7c7"]
    rows = audit_rows(groups, audit)
    sums_by = defaultdict(int)
    for r in rows:
        if r["kind"] != "outside paths":
            sums_by[r["label"]] += r["count"]
    labels = sorted(sums_by, key=lambda l: (-sums_by[l], l))
    rows = [{k: v for k, v in r.items() if k != "key"} for r in rows if r["label"] in labels]
    return alt.Chart(alt.Data(values=rows)).mark_bar().encode(
        y=alt.Y("label:N", sort=labels, title=None, axis=alt.Axis(labelLimit=320)),
        x=alt.X("sum(count):Q", title="Audit findings, all days", axis=alt.Axis(tickMinStep=1)),
        color=alt.Color("kind:N", sort=AUDIT_KINDS, scale=alt.Scale(domain=AUDIT_KINDS, range=colors), legend=alt.Legend(title=None, orient="top", columns=6)),
        row=alt.Row("state:N", title=None, header=alt.Header(labelFontWeight="bold", labelAngle=0, labelAlign="left")),
        tooltip=["label:N", "kind:N", "state:N", "sum(count):Q"]).resolve_scale(y="independent").properties(
        width=420, height=alt.Step(15), title="Appendix: audit findings per contestant (gray: mostly /tmp scratch writes)")


def short(n):
    return f"{n / 1000:.0f}k" if n < 1e6 else f"{n / 1e6:.1f}M"


def up(x):
    return f"{x - 1:+.0%}"


def time_split(groups, speed):
    """Per harness: share of wall time spent writing output at the measured speed, and the other seconds per model call."""
    tps = {(r["model"], r["provider"]): r["tokens_per_second"] for r in speed}
    acc = defaultdict(lambda: defaultdict(float))
    for (h, m, _), days in groups.items():
        rate = tps.get((m, PROVIDER[h]))
        if family(m) == "Qwen" or not rate:
            continue
        for r in days.values():
            secs = run_seconds(r)
            if secs:
                a = acc[h]
                a["secs"] += secs
                a["gen"] += int(r["output"]) / rate
                a["calls"] += int(r["calls"])
    return {h: {"gen_share": a["gen"] / a["secs"], "other_per_call": (a["secs"] - a["gen"]) / a["calls"]} for h, a in acc.items()}


def hosted_day_seconds(groups):
    """Median wall time of a solved day per harness, hosted models only."""
    secs = defaultdict(list)
    for (h, m, _), days in groups.items():
        if family(m) != "Qwen":
            secs[h] += [run_seconds(r) for d, r in days.items() if day_done(r, d) and run_seconds(r)]
    return {h: statistics.median(v) for h, v in secs.items()}


def hosted_day_seconds_all(groups):
    return statistics.median(run_seconds(r) for (_, m, _), days in groups.items() if family(m) != "Qwen" for d, r in days.items() if day_done(r, d) and run_seconds(r))


def context_per_call(groups):
    acc = defaultdict(lambda: [0, 0])
    for (h, m, _), days in groups.items():
        if family(m) != "Qwen":
            for r in days.values():
                acc[h][0] += run_tokens(r) - int(r["output"])
                acc[h][1] += int(r["calls"])
    return {h: a / c for h, (a, c) in acc.items()}


def local_stats(groups, speed):
    out = {}
    for m in ("Qwen3_8_27b", "Qwen4_35b_a3b"):
        runs = [(d, r) for (_, mm, _), days in groups.items() if mm == m for d, r in days.items()]
        solved_runs = [run_seconds(r) for d, r in runs if day_done(r, d) and run_seconds(r)]
        out[m] = {
            "tps": next(r["tokens_per_second"] for r in speed if r["model"] == m),
            "solved": sum(solved([r]) for _, r in runs), "possible": sum(len(parts(d)) for d, _ in runs),
            "median_s": statistics.median(solved_runs), "output": sum(int(r["output"]) for _, r in runs), "calls": sum(int(r["calls"]) for _, r in runs),
            "total": sum(run_tokens(r) for _, r in runs),
        }
    return out


def minutes(s):
    return f"{s / 60:.1f} min" if s >= 90 else f"{s:.0f} s"


def struggle_lines(groups):
    """Sub-bullets of contestants with a retry or failed part, grouped by what they share."""
    buckets = {"low": defaultdict(lambda: defaultdict(set)), "high": defaultdict(lambda: defaultdict(set)), "local": defaultdict(lambda: defaultdict(set))}
    seen = defaultdict(set)
    for (h, m, e), days in groups.items():
        miss = {d for d, r in days.items() if cell(d, r)[0] in ("Retry", "Failed")}
        if not miss:
            continue
        kind = "local" if family(m) == "Qwen" else "low" if e == "low" else "high"
        buckets[kind][model_name(m)][HARNESS[h]] |= miss
        seen[kind].add((h, m, e))
    titles = {"low": "Low effort", "high": "Higher effort, still missed", "local": "Local Qwen, which has no effort setting"}
    lines = []
    for kind, models in buckets.items():
        if not models:
            continue
        items = "; ".join(f"{m} on " + " and ".join(f"{h} (day {', '.join(map(str, sorted(days)))})" for h, days in hs.items()) for m, hs in models.items())
        lines.append(f"  - {titles[kind]}, {len(seen[kind])} contestants: {items}.")
    flawed = [k for k, d in groups.items() if not spotless(d)]
    fh = sum(k[0] == "FH" for k in flawed)
    fh_all = sum(k[0] == "FH" for k in groups)
    lines.append(f"  - FreeHand is on {fh} of the {len(flawed)}, and runs {fh_all} of the {len(groups)} contestants, so the harness is not the main cause. The models are.")
    return "\n".join(lines)


def spotless_text(groups):
    by_model = defaultdict(lambda: [0, 0])
    for k, d in groups.items():
        by_model[k[1]][1] += 1
        by_model[k[1]][0] += not spotless(d)
    clean = {m for m, (f, _) in by_model.items() if not f}
    vendors = {"Claude": "Anthropic", "GPT": "OpenAI", "Gemini": "Gemini"}
    listing = "; ".join(f"{vendors[fam]}: {', '.join(model_name(m) for m in MODELS if m in clean and family(m) == fam)}" for fam in vendors)
    return f"Spotless, on every harness and effort: mid tier and up models from Anthropic, OpenAI and Gemini all aced it ({listing})."


def story_md(groups, pairs, speed):
    counts = part_counts(groups)
    possible = sum(counts.values())
    first, got = counts["ok"], counts["ok"] + counts["retry"]
    spot = [k for k, d in groups.items() if spotless(d)]
    flawed = len([k for k, d in groups.items() if not spotless(d)])

    er = effort_rows(groups)
    med = {name: statistics.median(r["ratio"] for r in er if r["metric"] == name) for name in ("Cost", "Output tokens", "Total tokens")}
    worse, retry, reverse = effort_cases(groups)
    needed = sum(map(len, worse.values()))
    cases = matched_cases(groups)

    tr = tier_rows(groups)

    def tier(m, level):
        return next(r for r in tr if r["model"] == model_name(m) and r["level"] == level)

    ladder = lambda fam, level: ", ".join(f"{tier(m, level)['cost']:.2f} on {model_name(m)}" for m in LADDERS[fam])
    spread = {fam: tier(ms[-1], "low")["cost"] / tier(ms[0], "low")["cost"] for fam, ms in LADDERS.items()}
    top_bottom = {fam: tier(ms[-1], "high")["cost"] / tier(ms[0], "low")["cost"] for fam, ms in LADDERS.items()}
    smallest = [m for fam in ("Claude", "GPT") for m in LADDERS[fam][:1]]
    largest = [m for fam in ("Claude", "GPT") for m in LADDERS[fam][-1:]]
    share = lambda ms: sum(r["solved"] for m in ms for r in tr if r["model"] == model_name(m)) / sum(r["possible"] for m in ms for r in tr if r["model"] == model_name(m))
    effort_x = statistics.median(tier(m, "high")["cost"] / tier(m, "low")["cost"] for ms in LADDERS.values() for m in ms)

    status, outs = day_rows(groups)
    hard = sorted({s["day"] for s in status if s["runs"]})
    miss = {d: sum(s["runs"] for s in status if s["day"] == d) for d in hard}
    hard_out = [o["tokens"] for o in outs if o["day"] in hard]
    easy_out = [o["tokens"] for o in outs if o["day"] not in hard]
    top_out = max(outs, key=lambda o: o["tokens"])["day"]
    fails = failure_rows(groups)

    hr = harness_rows(groups)
    by_h = {(r["harness"], r["metric"]): r["median"] for r in hr if "median" in r}
    names = list(dict.fromkeys(r["harness"] for r in hr))
    extra = lambda metric: ", ".join(f"{1 / by_h[(h, metric)] - 1:+.0%} on {h}" for h in names)
    lost, hretry, won, _ = harness_outcomes(groups)
    ctx = context_per_call(groups)
    wins = sum(p["freehand"] < p["vendor"] for p in pairs)
    median_pct = statistics.median(p["pct"] for p in pairs)

    perfect_hosted = [(sums(groups[k])["cost"], k) for k in spot if family(k[1]) != "Qwen"]
    cheap, dear = min(perfect_hosted), max(perfect_hosted)

    tst = time_stats(groups)
    split = time_split(groups, speed)
    sp = {(r["model"], r["provider"]): r["tokens_per_second"] for r in speed}

    def faster(fam_models, fast, slow):
        return ", ".join(f"{model_name(m)} {sp[(m, fast)]:.0f} vs {sp[(m, slow)]:.0f}" for m in fam_models if (m, fast) in sp and (m, slow) in sp)

    hs = hosted_day_seconds(groups)

    ls = local_stats(groups, speed)
    q38, q4 = ls["Qwen3_8_27b"], ls["Qwen4_35b_a3b"]
    hosted_med = hosted_day_seconds_all(groups)
    q_solved = (q38["solved"] + q4["solved"]) / (q38["possible"] + q4["possible"])

    winner = min((sums(d)["cost"], k) for k, d in groups.items() if family(k[1]) != "Qwen" and len(d) == DAYS and sums(d)["solved"] == sums(d)["possible"])
    ranges = provider_ranges(groups)
    rank_text = ", ".join(f"{PROVIDER_NAME[fam]} {lo:.2f}" + (f" to {hi:.2f}" if hi != lo else "") for fam, (lo, hi) in ranges)
    mean_cost = {r["model"]: r for r in model_cost_rows(groups)}
    red_models = sorted((r for r in mean_cost.values() if r["failed"]), key=lambda r: -r["failed"] / r["n"])
    red_text = ", ".join(f"{r['model']} {r['failed']} / {r['n']}" for r in red_models)
    hard_text = ", ".join(map(str, hard[:-1])) + f" and {hard[-1]}"

    glance = f"""- Winner: the cheapest contestant to solve all {DAYS} days is {label(winner[1]).replace(', ', ' on ')}, for EUR {winner[0]:.2f}, see the [full ranking](https://aoc-2026-agent-benchmark.ramseskools.nl/contestants/).
- {first / possible:.1%} of all {possible:,} parts were right on the first try, and {len(spot)} of {len(groups)} contestants never missed one.
- High effort costs {up(med['Cost'])} per run and {up(med['Output tokens'])} output tokens against low, yet it changed the outcome in only {needed} of {cases} cases (a case is one puzzle part for one harness and model pair).
- Up to {max(spread.values()):.0f}x more expensive for bigger models: the largest model costs {spread['Claude']:.0f}x (Claude) and {spread['GPT']:.0f}x (GPT) the smallest at low effort, while the smallest solved {share(smallest):.0%} of parts against {share(largest):.0%}.
- Total tokens the vendor harnesses need on top of FreeHand, same model and effort: {extra('Total tokens')}.
- Wall time of Copilot CLI against FreeHand, same model, effort and provider: {tst['mean'] - 1:+.0%} on average, {tst['median'] - 1:+.0%} median.
- A hosted run takes a median {minutes(hs['CC'])} on Claude Code, {minutes(hs['CDX'])} on Codex and {minutes(hs['GHCP'])} on Copilot CLI.
- Local Qwen 4 writes {q4['tps']:.0f} tokens/s against {q38['tps']:.0f} for Qwen 3.8, and a median solved day takes {minutes(q4['median_s'])} against {minutes(hosted_med)} hosted."""

    main_md = f"""## 1. Cleanly scoped puzzles are easy for these agents

![Days with a failure or a retry](charts/misses.svg)

- {first:,} of {possible:,} parts ({first / possible:.1%}) were right on the first try, {got:,} ({got / possible:.1%}) were solved in the end, and {len(spot)} of {len(groups)} contestants never missed a part.
- {spotless_text(groups)}
- Some models struggled, {flawed} contestants had a retry or a failed part:
{struggle_lines(groups)}
- The chart lists only the contestants with a miss. Retry: a part needed a second or third attempt. Not run: the contestant has fewer than {DAYS} days.

## 2. Effort costs extra, but was rarely needed here

![Cost of raising the effort](charts/effort.svg)

- Going from low to high (xhigh for Opus 5.5 and Sol 6.2) costs a median {up(med['Cost'])} per run over {len({r['model'] for r in er})} models, writes {up(med['Output tokens'])} output tokens and processes {up(med['Total tokens'])} total tokens.
- The extra tokens are paid whether or not they were needed. A case is one puzzle part for one harness and model pair, so day 10 Part Two on Copilot CLI with MAI Code 2 Flash is one case. Of {cases} cases, low effort failed {needed} that high solved first try, and {sum(map(len, retry.values()))} more needed a retry at low only. The reverse happened {reverse} times.\n- The {needed} cases: {effort_detail(worse)}.
- Each model pools all its harnesses and days, since effort is not tied to a harness.

## 3. Bigger models cost far more

![Cost of solving all 12 days, one bar per hosted model](charts/cost-model.svg)

![Cost of solving all 12 days per model](charts/cost-tier.svg)

- Averaged over low and high effort, the cost of all {DAYS} days per model runs, in EUR: {rank_text}. Gemini is the most expensive, then Anthropic, then OpenAI, with MAI the cheapest.
- Each model in the chart is an aggregate of several contestants, over multiple harnesses and effort levels. The red labels mark models where contestants failed at least one part ({red_text}), so it is important to choose the right model for the job to get a correct outcome.
- At low effort, solving all {DAYS} days costs EUR {ladder('Claude', 'low')} ({spread['Claude']:.0f}x from smallest to largest). For GPT it is EUR {ladder('GPT', 'low')} ({spread['GPT']:.0f}x).
- Gemini 4 spans {spread['Gemini']:.0f}x from Hydrogen to Carbon at low effort.
- Raising the effort costs a median {up(effort_x)} per model, so the model tier moves the bill far more than the effort. The largest model at high effort costs {top_bottom['Claude']:.0f}x the smallest at low effort for Claude, {top_bottom['GPT']:.0f}x for GPT.
- The smallest models (Haiku 5.5, Luna 6) solved {share(smallest):.1%} of their parts, the largest (Opus 5.5, Sol 6.2) {share(largest):.1%}.
- Costs are list prices, see the data notes.

## 4. Four days were significantly harder: {hard_text}

![Which days hurt](charts/difficulty.svg)

- Days {', '.join(map(str, hard))} are where runs retry or fail. They account for all {sum(miss.values())} retries and failures, day {max(miss, key=miss.get)} for the most ({max(miss.values())} of {len(groups)} runs). The other {DAYS - len(hard)} days were solved first try by every run.
- On those days the median hosted run writes {short(min(hard_out))} to {short(max(hard_out))} output tokens, on the other days {short(min(easy_out))} to {short(max(easy_out))}. Day {top_out} takes the most.
- {len(fails)} parts failed in the end, see the appendix for how.

## 5. Harnesses increase token usage

![What the vendor harness needs on top of FreeHand](charts/bloat.svg)

![Wall time, Copilot CLI against FreeHand](charts/time.svg)

- For the same model and effort, the vendor harnesses need more than FreeHand. Total tokens: {extra('Total tokens')}. Model calls: {extra('Model calls')}. Output tokens: {extra('Output tokens')}.
- Every call re-sends the context: {ctx['CC'] / 1000:.0f}k tokens per call on Claude Code, {ctx['GHCP'] / 1000:.0f}k on Copilot CLI, {ctx['CDX'] / 1000:.0f}k on Codex, {ctx['FH'] / 1000:.0f}k on FreeHand.
- That is after I stripped the vendor harnesses: own config home, no global instructions, memory, skills or MCP servers, only file and shell tools (see the README). FreeHand is the minimal harness in this comparison.
- Cost follows: FreeHand is cheaper in {wins} of {len(pairs)} matchups, median {median_pct:+.0f}%, see the appendix. Cached tokens are cheap, so the token gap is bigger than the cost gap.
- Wall time is a different story: Copilot CLI and FreeHand both call GitHub Copilot, and Copilot CLI is {tst['mean'] - 1:+.0%} in wall time on average ({tst['median'] - 1:+.0%} median over {tst['pairs']} model and effort pairs) despite {1 / by_h[('Copilot CLI', 'Total tokens')] - 1:+.0%} total tokens. The extra tokens are mostly re-sent context, so they add little time.
- Not free: FreeHand failed {sum(lost.values())} parts the other harness solved ({', '.join(f'{k} x{v}' for k, v in lost.items())}) and won {sum(won.values())} ({', '.join(f'{k} x{v}' for k, v in won.items())}).

## 6. Most contestants solved every puzzle

![More expensive runs were mostly not needed](charts/saturation.svg)

- {len(perfect_hosted)} of {sum(family(k[1]) != 'Qwen' for k in groups)} hosted contestants never missed a part. The cheapest ran all {DAYS} days for EUR {cheap[0]:.2f} ({label(cheap[1])}), the dearest for EUR {dear[0]:.2f} ({label(dear[1])}), {dear[0] / cheap[0]:.0f}x apart with the same score.
- Only {len(hard)} of {DAYS} days ever resisted any run, and every model family got through the rest.
- One run per contestant on {DAYS} puzzles is too few to rank models by correctness, so cost and time are what is left to compare.

## 7. Provider inference speed determines the pace

![Generation speed per model and provider](charts/speed.svg)

The one-pager shows a small snippet of these provider speeds, this chart has the full result.

- The same model is faster at the model maker: Claude via Anthropic against GitHub Copilot, in tokens/s: {faster(LADDERS['Claude'], 'Anthropic', 'GitHub Copilot')}.
- Terra 6.1 and Sol 6.2 are about twice as fast via an Azure Foundry gateway as via GitHub Copilot ({faster(['GPT_6_1_Terra', 'GPT_6_2_Sol'], 'Azure Foundry gateway', 'GitHub Copilot')}). Luna 6 is the exception ({faster(['GPT_6_Luna'], 'Azure Foundry gateway', 'GitHub Copilot')}).
- Writing the output at these speeds is {split['CDX']['gen_share']:.0%} of the wall time on Codex, {split['CC']['gen_share']:.0%} on Claude Code and {split['GHCP']['gen_share']:.0%} on Copilot CLI. The rest is request latency and tool runs, {split['CDX']['other_per_call']:.1f} s per call on Codex, {split['CC']['other_per_call']:.1f} s on Claude Code and {split['GHCP']['other_per_call']:.1f} s on Copilot CLI.
- Median time to finish a solved day, hosted models: {minutes(hs['CC'])} on Claude Code (Anthropic), {minutes(hs['CDX'])} on Codex (Azure Foundry gateway), {minutes(hs['GHCP'])} on Copilot CLI (GitHub Copilot).
- Claude Code and Codex derive call time from timestamps, so Claude Code may come out up to 15% too fast. Copilot CLI logs the duration of each call.

## 8. Local models get there, slowly

![Time to finish a day, local Qwen against hosted](charts/local.svg)

| | Qwen 3.8 | Qwen 4 |
| --- | ---: | ---: |
| Generation speed | {q38['tps']:.0f} tokens/s | {q4['tps']:.0f} tokens/s |
| Parts solved | {q38['solved']:.0f} of {q38['possible']} | {q4['solved']:.0f} of {q4['possible']} |
| Median time of a solved day | {minutes(q38['median_s'])} | {minutes(q4['median_s'])} |
| Output tokens, all runs | {q38['output'] / 1e6:.2f}M | {q4['output'] / 1e6:.2f}M |
| Model calls | {q38['calls']} | {q4['calls']} |
| Total tokens | {q38['total'] / 1e6:.0f}M | {q4['total'] / 1e6:.0f}M |

- Both ran directly with the ollama serve CLI on a MacBook M5 Pro with 64 GB (`qwen4:35b-a3b-nvfp4` and `qwen3.8:27b`), each through Copilot CLI and FreeHand. Together they solved {q_solved:.0%} of their parts, hosted models {sum(counts[k] for k in ('ok', 'retry')) / possible:.0%}.
- A median solved day takes {minutes(q4['median_s'])} on Qwen 4 and {minutes(q38['median_s'])} on Qwen 3.8, against {minutes(hosted_med)} on hosted models.
- Qwen 4 is {q4['tps'] / q38['tps']:.1f}x faster at generating, and the two wrote about the same output tokens ({q38['output'] / 1e6:.2f}M and {q4['output'] / 1e6:.2f}M). The speed explains the win, not better answers: Qwen 4 solved {q4['solved']:.0f} parts, Qwen 3.8 {q38['solved']:.0f}.
- The tag `35b-a3b` reads as a 35B mixture-of-experts model with 3B active parameters, which would explain the speed against the dense 27B. That is my reading of the name, not something I measured.
- Qwen 4 is not trouble free: Ollama's MLX runner crashed during long generations, see [notes.md](notes.md#qwen-reruns-2026-12-11).
- {qwen_note(groups)}

## Lessons learned

I didn't get to experience the fun of solving these puzzles myself.

**I'm impressed with how capable these agents were at solving these relatively hard puzzles.**

- While I think it is fun letting agents work for me, it is not as much fun as solving the puzzles yourself.
- In this case the provider harnesses were not needed, but did consume a lot more tokens, so it is interesting to try out a more 'lean' harness such as [FreeHand](https://github.com/microsoft/FreeHand).
- Bigger, more intelligent models are often not needed, and only more expensive.
- More effort is often not needed, and only more expensive.
"""
    return glance, main_md


def appendix_md(groups, pairs, audit, speed):
    cost_rows, tok_rows = per_part_rows(groups, True, "cost"), per_part_rows(groups, True, "total")
    cost_c, tok_c = per_part_rows(groups, False, "cost"), per_part_rows(groups, False, "total")
    fails = failure_rows(groups)
    kinds = {kind: sum(f["kind"] == kind for f in fails) for kind in FAIL_KINDS}
    _, tmed = token_points(groups)
    lo_m, hi_m = min(tmed, key=tmed.get), max(tmed, key=tmed.get)
    hr = harness_rows(groups)
    by_h = {(r["harness"], r["metric"]): r["median"] for r in hr if "median" in r}
    names = list(dict.fromkeys(r["harness"] for r in hr))
    blocked = defaultdict(int)
    for r in audit_rows(groups, audit):
        if r["state"] == BLOCKED and r["kind"] in ("git", "network", "other solutions", "hub files"):
            blocked[HARNESS[r["key"][0]]] += r["count"]
    top = max(blocked, key=blocked.get)
    hosted = [(k, d) for k, d in groups.items() if family(k[1]) != "Qwen"]
    tok = [tokens(d) for _, d in hosted]
    total = sum(sum(t.values()) for t in tok)
    cache_share = sum(t["cache_read"] for t in tok) / total
    wins = sum(p["freehand"] < p["vendor"] for p in pairs)
    median_pct = statistics.median(p["pct"] for p in pairs)

    def versus(metric):
        return ", ".join(f"{by_h[(h, metric)]:.2f}x of {h}" for h in names)

    def span(rows, unit=lambda v: f"{v:.4f}"):
        return f"{unit(rows[0]['per_solved'])} ({rows[0]['label']}) to {unit(rows[-1]['per_solved'])} ({rows[-1]['label']}), {rows[-1]['per_solved'] / rows[0]['per_solved']:.0f}x"

    table = "\n".join(f"| {model_name(r['model'])} | {r['provider']} | {int(r['responses']):,} | {r['tokens_per_second']:.0f} |" for r in speed)
    return f"""## Appendix

### Tokens burned

![Tokens burned per contestant](charts/tokens.svg)

- Hosted contestants burned {fmt(total)} tokens, {cache_share:.0%} of them cache reads.
- Toggle token types and the family in report.html.

### Total tokens per day

![Total tokens per day](charts/tokens-per-day.svg)

- Total tokens are input, output, cache write and cache read. Wall time is left out because generation speed differs per provider.
- The median day takes {short(tmed[lo_m])} tokens for {lo_m} up to {short(tmed[hi_m])} for {hi_m}.
- One dot per run, so days that were not fully solved are included. Tokens are only logged per run, not per part.

### Cost: FreeHand vs vendor harness

![Cost, FreeHand vs vendor harness](charts/cost.svg)

- FreeHand is cheaper in {wins} of {len(pairs)} matchups, median {median_pct:+.0f}%.
- Copilot CLI and FreeHand report AI credits (USD 0.01 each, USD 1 = EUR {USD_EUR}). Claude Code and Codex report codeburn list price estimates in EUR. These are two different sources.

### FreeHand against other harnesses, per pair

![FreeHand against each other harness](charts/harness.svg)

- For the same model and effort, FreeHand makes a median {versus('Model calls')} in model calls, and {versus('Output tokens')} in output tokens.
- Total tokens are {versus('Total tokens')}, but each harness reports caching differently, so read that with care.
- {harness_note(groups)}

### How failures ended

![How failed parts ended](charts/failures.svg)

- {len(fails)} parts failed: {kinds[FAIL_KINDS[0]]} never submitted an answer (gave up or hit the cap, runs.csv does not separate them), {kinds[FAIL_KINDS[1]]} stopped after 1 or 2 wrong answers, {kinds[FAIL_KINDS[2]]} used all 3 attempts.
- How each run failed, and why, is on [Why runs failed](failures.md).

### Cost and tokens per correct part

![Cost per correct part](charts/cost-per-part.svg)

![Tokens per correct part](charts/tokens-per-part.svg)

- Pooled over harnesses, cost per correct part runs from EUR {span(cost_rows)}.
- Tokens per correct part run from {span(tok_rows, short)}.

![Cost per correct part, per contestant](charts/cost-per-part-contestant.svg)

![Tokens per correct part, per contestant](charts/tokens-per-part-contestant.svg)

- Per contestant, cost per correct part runs from EUR {span(cost_c)}.
- Per contestant, tokens per correct part run from {span(tok_c, short)}.

### Generation speed

Output tokens per second, over responses with 500+ output tokens, pooled across effort levels and days.

| Model | Provider | Responses | Tokens/s |
| --- | --- | ---: | ---: |
{table}

### Audit findings

![Audit findings per contestant](charts/audit.svg)

- {sum(blocked.values())} findings were sandbox-blocked attempts at git, network, other solutions or hub files, {blocked[top]} of them from {top}. Counts come from [audit.csv](audit.csv), see `hub.audit_counts`.
- Gray "outside paths" findings are mostly blocked writes to /tmp. Tool output that merely mentioned a hub file name is left out.
"""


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
    audit = read("audit.csv")
    charts = {
        "misses": misses_chart(groups), "effort": effort_chart(groups), "cost-model": model_cost_chart(groups), "cost-tier": tier_chart(groups),
        "difficulty": difficulty_chart(groups), "bloat": bloat_chart(groups), "saturation": saturation_chart(groups),
        "speed": speed_chart(speed), "time": time_chart(groups), "local": local_chart(groups),
        "tokens": tokens_chart(groups), "tokens-per-day": token_strip_chart(groups), "cost": cost_chart(pairs),
        "harness": harness_chart(groups), "failures": failures_chart(groups),
        "cost-per-part": per_part_chart(groups, True, "cost"), "tokens-per-part": per_part_chart(groups, True, "total"),
        "cost-per-part-contestant": per_part_chart(groups, False, "cost"), "tokens-per-part-contestant": per_part_chart(groups, False, "total"),
        "audit": audit_chart(groups, audit),
    }
    for name, chart in charts.items():
        chart.configure(background="white").save(CHARTS / f"{name}.svg")
    alt.vconcat(*charts.values(), spacing=48).resolve_scale(color="independent").properties(title="Advent of Code 2026 results").save(HERE / "report.html")

    glance, story = story_md(groups, pairs, speed)
    md = f"""# Things I learned from letting AI coding agents solve Advent of Code 2026

Built from [runs.csv](runs.csv), [attempts.csv](attempts.csv), [speed.csv](speed.csv) and [audit.csv](audit.csv) by [report.py](report.py). Hover and filters are in [report.html](report.html).

{DAYS} days, {sum(map(len, groups.values()))} runs, 3 attempts per part.

{len({k[0] for k in groups})} harnesses x {len({k[1] for k in groups})} models x 2 effort levels (low, high) = {len(groups)} agent contestants*

\\* Not every combination ran: a selection was made by compatibility and availability.

## At a glance

{glance}

{story}
## Data notes

- Runs with `valid` set to `no` are left out.
- Input, cache write and cache read don't overlap. Output includes reasoning, which FreeHand doesn't record.
- Gemini, MAI and local models report no cache writes.
- Local Qwen is free, so it stays out of the cost charts and the "All hosted" view.
- Day 12 has only Part One, so it counts as one part in the totals and percentages.
- Total tokens are input, output, cache write and cache read added up.
- Cost is a list price: Claude Code and Codex from codeburn in EUR, Copilot CLI and FreeHand from AI credits.
- Wall time is the sum of the attempt times in attempts.csv. A part that was never answered has no time, so those runs are left out of the time medians.
- Model families are compared on their own price ladder (Haiku, Sonnet, Opus; Luna, Terra, Sol; Hydrogen, Neon, Argon, Carbon), not across families.

{appendix_md(groups, pairs, audit, speed)}"""
    (HERE / "REPORT.md").write_text(md)
    print(f"charts, report.html and REPORT.md written to {HERE}")


if __name__ == "__main__":
    main()
