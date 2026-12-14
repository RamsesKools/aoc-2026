# /// script
# requires-python = ">=3.12"
# dependencies = ["altair>=5.4", "vl-convert-python>=1.7"]
# ///
"""Charts, REPORT.md and report.html from results/runs.csv and results/speed.csv.

Usage: uv run results/report.py
"""

import csv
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
    "MAI_Code_2_Flash": "MAI Code 2", "Qwen3_8_27b": "Qwen 3.8", "Qwen4_35b_a3b": "Qwen 4",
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
                        worse[model_name(m)].append((d, p))
                    elif lo == "retry" and up == "ok":
                        retry[model_name(m)].append((d, p))
                    elif up != "ok" and lo == "ok":
                        reverse += 1
    return worse, retry, reverse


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
    detail = ", ".join(f"{m} x{len(v)} (day {', '.join(sorted({str(d) for d, _ in v}, key=int))})" for m, v in worse.items())
    note = f"Higher effort was needed for {sum(map(len, worse.values()))} parts: low never got them right, high did first try: {detail}."
    note2 = f"{sum(map(len, retry.values()))} more parts needed a retry at low but not at high. The reverse happened {reverse} times."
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


def harness_note(groups):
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


def extra_sections(groups, audit):
    """Markdown for the sections on effort, days, failures, tokens, harnesses and cost per part, and for the appendix."""
    er = effort_rows(groups)
    med = {name: statistics.median(r["ratio"] for r in er if r["metric"] == name) for name in ("Cost", "Output tokens", "Total tokens")}
    worse, retry, reverse = effort_cases(groups)
    status, outs = day_rows(groups)
    hard = sorted({s["day"] for s in status if s["runs"]})
    hard_out = [o["tokens"] for o in outs if o["day"] in hard]
    easy_out = [o["tokens"] for o in outs if o["day"] not in hard]
    fails = failure_rows(groups)
    kinds = {kind: sum(f["kind"] == kind for f in fails) for kind in FAIL_KINDS}
    _, tmed = token_points(groups)
    lo_m, hi_m = min(tmed, key=tmed.get), max(tmed, key=tmed.get)
    hr = harness_rows(groups)
    by_h = {(r["harness"], r["metric"]): r["median"] for r in hr if "median" in r}
    names = list(dict.fromkeys(r["harness"] for r in hr))

    def versus(metric):
        return ", ".join(f"{by_h[(h, metric)]:.2f}x of {h}" for h in names)

    cost_rows, tok_rows = per_part_rows(groups, True, "cost"), per_part_rows(groups, True, "total")
    cost_c, tok_c = per_part_rows(groups, False, "cost"), per_part_rows(groups, False, "total")
    blocked = defaultdict(int)
    for r in audit_rows(groups, audit):
        if r["state"] == BLOCKED and r["kind"] in ("git", "network", "other solutions", "hub files"):
            blocked[HARNESS[r["key"][0]]] += r["count"]
    top = max(blocked, key=blocked.get)

    def span(rows, f, unit=lambda v: f"{v:.4f}"):
        return f"{unit(rows[0]['per_solved'])} ({rows[0]['label']}) to {unit(rows[-1]['per_solved'])} ({rows[-1]['label']}), {rows[-1]['per_solved'] / rows[0]['per_solved']:.0f}x"

    main_md = f"""## Effort

![Cost of raising the effort](charts/effort.svg)

- Over {len(set(r['model'] for r in er))} models, going from low to high (xhigh for Opus 5.5 and Sol 6.2) costs a median {med['Cost']:.1f}x per run, writes {med['Output tokens']:.1f}x the output tokens and processes {med['Total tokens']:.1f}x the total tokens.
- Higher effort was needed for {sum(map(len, worse.values()))} parts that low never got right and high got first try. {sum(map(len, retry.values()))} more needed a retry at low only. The reverse happened {reverse} times.
- Each model pools all its harnesses and days, since effort is not tied to a harness.

## Difficulty by day

![Which days hurt](charts/difficulty.svg)

- Days {', '.join(map(str, hard))} are where runs retry or fail.
- On those days the median hosted run writes {short(min(hard_out))} to {short(max(hard_out))} output tokens, on the other days {short(min(easy_out))} to {short(max(easy_out))}.

## How failures ended

![How failed parts ended](charts/failures.svg)

- {len(fails)} parts failed: {kinds[FAIL_KINDS[0]]} never submitted an answer (gave up or hit the cap, runs.csv does not separate them), {kinds[FAIL_KINDS[1]]} stopped after 1 or 2 wrong answers, {kinds[FAIL_KINDS[2]]} used all 3 attempts.

## Tokens to finish a day

![Total tokens per day](charts/tokens-per-day.svg)

- Total tokens are input, output, cache write and cache read. Wall time is left out because generation speed differs per provider.
- The median day takes {short(tmed[lo_m])} tokens for {lo_m} up to {short(tmed[hi_m])} for {hi_m}.
- One dot per run, so days that were not fully solved are included. Tokens are only logged per run, not per part.

## FreeHand against other harnesses

![FreeHand against each other harness](charts/harness.svg)

- For the same model and effort, FreeHand makes a median {versus('Model calls')} in model calls, and {versus('Output tokens')} in output tokens.
- Total tokens are {versus('Total tokens')}, but each harness reports caching differently, so read that with care.
- {harness_note(groups)}

## Cost and tokens per correct part

![Cost per correct part](charts/cost-per-part.svg)

![Tokens per correct part](charts/tokens-per-part.svg)

- Pooled over harnesses, cost per correct part runs from EUR {span(cost_rows, 'cost')}.
- Tokens per correct part run from {span(tok_rows, 'total', short)}.
- {qwen_note(groups)}
"""
    appendix_md = f"""## Appendix

### Cost and tokens per correct part, per contestant

![Cost per correct part, per contestant](charts/cost-per-part-contestant.svg)

![Tokens per correct part, per contestant](charts/tokens-per-part-contestant.svg)

- Cost per correct part runs from EUR {span(cost_c, 'cost')}.
- Tokens per correct part run from {span(tok_c, 'total', short)}.

### Audit findings

![Audit findings per contestant](charts/audit.svg)

- {sum(blocked.values())} findings were sandbox-blocked attempts at git, network, other solutions or hub files, {blocked[top]} of them from {top}. Counts come from [audit.csv](audit.csv), see `hub.audit_counts`.
- Gray "outside paths" findings are mostly blocked writes to /tmp. Tool output that merely mentioned a hub file name is left out.
"""
    return main_md, appendix_md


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
        "tokens": tokens_chart(groups), "cost": cost_chart(pairs), "misses": misses_chart(groups),
        "effort": effort_chart(groups), "difficulty": difficulty_chart(groups), "failures": failures_chart(groups),
        "tokens-per-day": token_strip_chart(groups), "harness": harness_chart(groups),
        "cost-per-part": per_part_chart(groups, True, "cost"), "tokens-per-part": per_part_chart(groups, True, "total"),
        "cost-per-part-contestant": per_part_chart(groups, False, "cost"), "tokens-per-part-contestant": per_part_chart(groups, False, "total"),
        "audit": audit_chart(groups, audit),
    }
    for name, chart in charts.items():
        chart.configure(background="white").save(CHARTS / f"{name}.svg")
    alt.vconcat(*charts.values(), spacing=48).resolve_scale(color="independent").properties(title="Advent of Code 2026 results").save(HERE / "report.html")
    extra_md, appendix_md = extra_sections(groups, audit)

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

Built from [runs.csv](runs.csv), [speed.csv](speed.csv) and [audit.csv](audit.csv) by [report.py](report.py). Hover and filters are in [report.html](report.html).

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

{extra_md}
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
- Total tokens are input, output, cache write and cache read added up.

{appendix_md}"""
    (HERE / "REPORT.md").write_text(md)
    print(f"charts, report.html and REPORT.md written to {HERE}")


if __name__ == "__main__":
    main()
