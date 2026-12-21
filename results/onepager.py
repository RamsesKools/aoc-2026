# /// script
# requires-python = ">=3.12"
# dependencies = ["altair>=5.4", "vl-convert-python>=1.7", "markdown>=3.5"]
# ///
"""One-page summary of the benchmark: results/onepager.html, and with --export a PDF and PNG previews.

The HTML is self-contained and responsive on screen, and prints as two A4 pages: the one-pager and results/method.md.
Open it with #dark or #light to force a theme, #a4 to preview the print layout of page 1 and #p2 for page 2.

Usage: uv run results/onepager.py [--export] [--og] [--social]
--og writes the dark 1200x630 link preview results/web/docs/og.png.
--social writes the og and podium cards to results/onepager, landscape and portrait, each in light and dark.
"""

import base64
import html
import json
import math
import re
from functools import partial
import statistics
import subprocess
import sys
from pathlib import Path

import markdown

import ascii_art as A
import provider_icons
import report as R

HERE = Path(__file__).resolve().parent
OUT = HERE / "onepager"
STATS = json.loads((HERE / "repostats.json").read_text())
SCREEN = (1512, 900)
A4 = (794, 1123)

FAMILY_VAR = {"Claude": "var(--claude)", "GPT": "var(--gpt)", "Gemini": "var(--gemini)", "MAI": "var(--mai)"}
HARNESS_VAR = {"Claude Code": "var(--claude)", "Codex": "var(--gpt)", "Copilot CLI": "var(--gemini)", "FreeHand": "var(--amber)"}


def esc(s):
    return html.escape(str(s))


def t(x, y, s, cls="lbl", anchor="start", extra=""):
    return f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" text-anchor="{anchor}" {extra}>{esc(s)}</text>'


def svg(w, h, body, label, cls="chart"):
    return f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}" class="{cls}">{body}</svg>'


def pct(x):
    return f"{x:+.0%}"


def secs(s):
    return f"{s / 60:.1f} min" if s >= 90 else f"{s:.0f} s"


def facts():
    g = R.contestants()
    speed = R.speed_rows()
    counts = R.part_counts(g)
    possible = sum(counts.values())
    er = R.effort_rows(g)
    effort = {}
    for name in ("Cost", "Output tokens", "Total tokens"):
        vals = [r["ratio"] - 1 for r in er if r["metric"] == name]
        effort[name] = (statistics.median(vals), min(vals), max(vals))
    worse, retry, reverse = R.effort_cases(g)
    tiers = R.tier_rows(g)
    status, outs = R.day_rows(g)
    miss = {d: sum(s["runs"] for s in status if s["day"] == d) for d in range(1, R.DAYS + 1)}
    hr = R.harness_rows(g)
    extra = {(r["harness"], r["metric"]): 1 / r["median"] - 1 for r in hr if "median" in r}
    tst = R.time_stats(g)
    local = R.local_stats(g, speed)
    sp = {(r["model"], r["provider"]): r["tokens_per_second"] for r in speed}
    sat = [{"label": R.label(k), "family": R.family(k[1]), "cost": R.sums(d)["cost"], "solved": R.sums(d)["solved"] / R.sums(d)["possible"]}
           for k, d in g.items() if R.family(k[1]) != "Qwen"]
    complete = sorted((R.sums(d)["cost"], k) for k, d in g.items() if len(d) == R.DAYS and R.sums(d)["solved"] == R.sums(d)["possible"])
    qwen_secs = statistics.median(R.run_seconds(r) for (_, m, _), days in g.items() if R.family(m) == "Qwen" for d, r in days.items() if R.day_done(r, d) and R.run_seconds(r))
    laddered = {m for ms in R.LADDERS.values() for m in ms}
    unmapped = sorted({R.model_name(k[1]) for k in g if R.family(k[1]) != "Qwen" and k[1] not in laddered})
    spot = [k for k, d in g.items() if R.spotless(d)]
    return {
        "groups": g, "counts": counts, "possible": possible, "spotless": len(spot), "contestants": len(g), "runs": sum(map(len, g.values())),
        "models": len({k[1] for k in g}), "effort": effort, "needed": sum(map(len, worse.values())), "cases": R.matched_cases(g),
        "tiers": tiers, "miss": miss, "out": {o["day"]: o["tokens"] for o in outs}, "extra": extra,
        "hosted_secs": R.hosted_day_seconds(g), "hosted_all": R.hosted_day_seconds_all(g), "local": local, "sp": sp, "sat": sat,
        "all_tokens": sum(R.sums(d)["total"] for d in g.values()), "time_vs_fh": tst, "winner": complete[0], "qwen_secs": qwen_secs, "unmapped": unmapped,
        "hard": sorted(d for d, n in miss.items() if n),
    }


def tier_cost(f, model, level):
    return next(r for r in f["tiers"] if r["model"] == R.model_name(model) and r["level"] == level)


def tier_ratio(f, fam, level="low", top_level="low"):
    ms = R.LADDERS[fam]
    return tier_cost(f, ms[-1], top_level)["cost"] / tier_cost(f, ms[0], level)["cost"]


def ytitle(x, y0, y1, s):
    return t(x, (y0 + y1) / 2, s, "lbl", "middle", f'transform="rotate(-90 {x} {(y0 + y1) / 2})"')


def both(fn, f):
    return fn(f, False, "chart a4v") + fn(f, True, "chart sv")


def chart_saturation(f, tall=False, cls="chart"):
    dy = 100 if tall else 0
    w, h, x0, x1, y0, y1 = 340, 128 + dy, 46, 326, 22, 86 + dy
    lx = lambda c: x0 + (math.log10(c) - math.log10(0.05)) / (math.log10(10) - math.log10(0.05)) * (x1 - x0)
    ly = lambda v: y1 - (v - 0.8) / 0.2 * (y1 - y0)
    b = []
    for v in (0.8, 0.9, 1.0):
        b.append(f'<line x1="{x0}" x2="{x1}" y1="{ly(v):.1f}" y2="{ly(v):.1f}" class="grid"/>' + t(x0 - 5, ly(v) + 3, f"{v:.0%}", "lbl", "end"))
    for c in (0.1, 1, 10):
        b.append(f'<line x1="{lx(c):.1f}" x2="{lx(c):.1f}" y1="{y0}" y2="{y1}" class="grid"/>' + t(lx(c) if c < 10 else x1, y1 + 12, f"EUR {c:g}", "lbl", "middle" if c < 10 else "end"))
    for r in f["sat"]:
        b.append(f'<circle cx="{lx(r["cost"]):.1f}" cy="{ly(r["solved"]):.1f}" r="3.4" fill="{FAMILY_VAR[r["family"]]}" opacity=".78"><title>{esc(r["label"])}</title></circle>')
    lg = x0
    for fam in FAMILY_VAR:
        b.append(f'<circle cx="{lg + 3}" cy="8" r="3.2" fill="{FAMILY_VAR[fam]}"/>' + t(lg + 9, 11, fam))
        lg += 58
    b.append(ytitle(8, y0, y1, "% parts solved"))
    b.append(t((x0 + x1) / 2, y1 + 28, "cost of all 12 days, log scale", "lbl", "middle"))
    return svg(w, h, "".join(b), "Share of puzzle parts solved against cost per hosted contestant", cls)


def chart_effort(f, tall=False, cls="chart"):
    step, bh = (60, 20) if tall else (30, 14)
    w, h, x0, x1, top = 340, 132 + 2 * (step - 30), 98, 300, 8
    scale = lambda v: x0 + v / 2.9 * (x1 - x0)
    end = top + 14 + 2 * step
    b = []
    for v in (0, 1, 2):
        b.append(f'<line x1="{scale(v):.1f}" x2="{scale(v):.1f}" y1="{top - 6}" y2="{end + 18}" class="grid"/>' + t(scale(v), end + 32, f"+{v * 100}%", "lbl", "middle"))
    for i, (name, (med, lo, hi)) in enumerate(f["effort"].items()):
        y = top + 14 + i * step
        b.append(t(0, y + 4, name, "val2") + f'<line x1="{scale(lo):.1f}" x2="{scale(hi):.1f}" y1="{y}" y2="{y}" class="whisk"/>')
        b.append(f'<line x1="{scale(lo):.1f}" x2="{scale(lo):.1f}" y1="{y - 4}" y2="{y + 4}" class="whisk"/><line x1="{scale(hi):.1f}" x2="{scale(hi):.1f}" y1="{y - 4}" y2="{y + 4}" class="whisk"/>')
        b.append(f'<rect x="{x0}" y="{y - bh / 2}" width="{scale(med) - x0:.1f}" height="{bh}" rx="2" fill="var(--blue)" opacity=".9"/>')
        b.append(t(scale(hi) + 6, y + 4, pct(med), "val"))
    b.append(t((x0 + x1) / 2, end + 46, "percent increase from low to high effort", "lbl", "middle"))
    return svg(w, h, "".join(b), "Median extra cost and tokens for high against low effort, with the range over 11 models", cls)


PROVIDER_NAME = {"Claude": "Anthropic", "GPT": "OpenAI", "Gemini": "Gemini", "MAI": "MAI"}


def cost_rows(f):
    """EUR to run all 12 days per hosted model, mean of its low and high effort, pooled over harnesses."""
    acc = {}
    for (_, m, e), days in f["groups"].items():
        if R.family(m) == "Qwen" or e not in ("low", "high", "xhigh"):
            continue
        s = R.sums(days)
        a = acc.setdefault(m, {}).setdefault(e, dict.fromkeys(("cost", "runs", "solved", "possible", "n", "failed"), 0.0))
        for k in ("cost", "runs", "solved", "possible"):
            a[k] += s[k]
        a["n"] += 1
        a["failed"] += s["solved"] < s["possible"]
    rows = []
    for m, levels in acc.items():
        per_level = [a["cost"] / a["runs"] * R.DAYS for a in levels.values()]
        rows.append({"model": R.model_name(m), "family": R.family(m), "cost": sum(per_level) / len(per_level),
                     "failed": int(sum(a["failed"] for a in levels.values())), "n": int(sum(a["n"] for a in levels.values()))})
    return sorted(rows, key=lambda r: r["cost"])


def cost_aside(f):
    rows = cost_rows(f)
    span = {}
    for r in rows:
        lo, hi = span.get(r["family"], (r["cost"], r["cost"]))
        span[r["family"]] = (min(lo, r["cost"]), max(hi, r["cost"]))
    order = sorted(span, key=lambda fam: sum(span[fam]), reverse=True)
    lead = {0: "is the most expensive", len(order) - 1: "is the cheapest"}
    items = ""
    for i, fam in enumerate(order):
        lo, hi = span[fam]
        cost = f"EUR {lo:.2f}" if lo == hi else f"EUR {lo:.2f} to {hi:.2f}"
        items += f"<li><b>{PROVIDER_NAME[fam]}</b> {lead.get(i, 'comes next')}, {cost}</li>"
    return (f'<div class="aside"><h5>From the chart</h5><ul>{items}</ul>'
            '<p class="note">Cost for all 12 days. High effort is xhigh for Opus 5.5 and Sol 6.2. Qwen is left out, it runs locally for free.</p>'
            '<h5 class="red">Red labels</h5><ul class="small">'
            '<li>Each model is an aggregate of several contestants, over multiple harnesses and effort levels.</li>'
            '<li>These models did not always solve every part, so it is important to choose the right model for the job to get a correct outcome.</li></ul></div>')


def chart_cost(f):
    rows = cost_rows(f)
    w, x0, top, gap, bar = 440, 96, 20, 15, 11
    peak = 6
    sc = lambda v: x0 + v / peak * (w - x0 - 120)
    base = top + len(rows) * gap
    b = []
    for v in range(0, peak + 1, 2):
        b.append(f'<line x1="{sc(v):.1f}" x2="{sc(v):.1f}" y1="{top - 4}" y2="{base}" class="grid"/>' + t(sc(v), base + 10, f"{v}", "lbl", "middle"))
    for i, r in enumerate(rows):
        y = top + i * gap
        bad = r["failed"] > 0
        b.append(t(x0 - 5, y + bar - 2, r["model"], "val3 red" if bad else "val3", "end"))
        b.append(f'<rect x="{x0}" y="{y:.1f}" width="{sc(r["cost"]) - x0:.1f}" height="{bar}" rx="1.5" fill="{FAMILY_VAR[r["family"]]}"><title>{esc(r["model"])}: EUR {r["cost"]:.2f}</title></rect>')
        b.append(t(sc(r["cost"]) + 4, y + bar - 2, f"{r['cost']:.2f}", "val3"))
        if bad:
            b.append(t(sc(r["cost"]) + 32, y + bar - 2, f"{r['failed']} / {r['n']} contestants failed at least one part", "val3 red"))
    lg = x0
    for fam, name in PROVIDER_NAME.items():
        b.append(f'<rect x="{lg}" y="1" width="8" height="8" rx="1.5" fill="{FAMILY_VAR[fam]}"/>' + t(lg + 12, 9, name))
        lg += 72
    b.append(ytitle(8, top, base, "model"))
    b.append(t((x0 + sc(peak)) / 2, base + 22, "EUR to solve all 12 days, mean of low and high effort", "lbl", "middle"))
    return svg(w, base + 28, "".join(b), "Cost of solving all 12 days per model, averaged over effort levels, coloured by provider")


def chart_days(f):
    w, h, base, top, x0 = 340, 120, 80, 24, 40
    peak = 14000
    ly = lambda v: base - v / peak * (base - top)
    b = []
    for v in (0, 5000, 10000):
        b.append(f'<line x1="{x0}" x2="334" y1="{ly(v):.1f}" y2="{ly(v):.1f}" class="{"axis" if v == 0 else "grid"}"/>' + t(x0 - 5, ly(v) + 3, f"{v // 1000}k", "lbl", "end"))
    step = (334 - x0) / R.DAYS
    for d in range(1, R.DAYS + 1):
        x = x0 + step * (d - 1) + 3
        hard = f["miss"][d] > 0
        bh = f["out"][d] / peak * (base - top)
        b.append(f'<rect x="{x:.1f}" y="{base - bh:.1f}" width="{step - 6:.1f}" height="{bh:.1f}" rx="1.5" fill="{"var(--red)" if hard else "var(--blue)"}" opacity="{.95 if hard else .55}"><title>Day {d}: median {f["out"][d] / 1000:.1f}k output tokens, {f["miss"][d]} of 48 contestants missed</title></rect>')
        b.append(t(x + (step - 6) / 2, base + 12, str(d), "lbl", "middle"))
        if hard:
            b.append(t(x + (step - 6) / 2, base - bh - 4, str(f["miss"][d]), "val3 red", "middle"))
    b.append(f'<rect x="{x0}" y="2" width="8" height="8" fill="var(--blue)" opacity=".55"/>' + t(x0 + 12, 10, "all contestants perfect") + f'<rect x="{x0 + 146}" y="2" width="8" height="8" fill="var(--red)"/>' + t(x0 + 158, 10, "some agents failed"))
    b.append(ytitle(8, top, base, "median output tokens"))
    b.append(t((x0 + 334) / 2, base + 26, "day", "lbl", "middle"))
    return svg(w, h, "".join(b), "Median output tokens per day, with the number of contestants that missed")


def hbars(rows, w=340, x0=92, fmt=str, top=10, gap=23, bar=11):
    peak = max(v for _, v, _, _ in rows)
    sc = lambda v: v / peak * (w - x0 - 64)
    b = []
    for i, (name, v, color, sub) in enumerate(rows):
        y = top + i * gap
        b.append(t(0, y + 10, name, "val2") + (t(0, y + 21, sub, "lbl2") if sub else ""))
        b.append(f'<rect x="{x0}" y="{y}" width="{max(sc(v), 1.5):.1f}" height="{bar}" rx="2" fill="{color}"/>')
        b.append(t(x0 + sc(v) + 6, y + 11, fmt(v), "val"))
    return "".join(b), top + len(rows) * gap


def chart_bloat(f):
    order = ["Claude Code", "Codex", "Copilot CLI"]
    rows = [(n, f["extra"][(n, "Total tokens")], HARNESS_VAR[n], None) for n in order]
    body, ht = hbars(rows, fmt=pct, top=8)
    calls = "  ".join(f"{n.split()[0]} {pct(f['extra'][(n, 'Model calls')])}" for n in order)
    note = t(0, ht + 10, "model calls: " + calls, "lbl2")
    return svg(340, ht + 18, body + note, "Extra total tokens of vendor harnesses against FreeHand")


FREEHAND = "https://github.com/microsoft/FreeHand"
REPO = "https://github.com/RamsesKools/aoc-2026"
SITE = "https://aoc-2026-agent-benchmark.ramseskools.nl/"
GH_ICON = '<svg class="gh-icon" viewBox="0 0 16 16" aria-hidden="true"><path fill="currentColor" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>'
METHOD = HERE / "method.md"
TITLE = "Things I learned from letting AI agents solve Advent of Code 2026"
OLLAMA = {"Qwen 4": "qwen4:35b-a3b-nvfp4", "Qwen 3.8": "qwen3.8:27b"}


def chart_time(f):
    hs = f["hosted_secs"]
    order = [("Anthropic", "Claude Code", hs["CC"], HARNESS_VAR["Claude Code"]), ("Azure Foundry gateway", "Codex", hs["CDX"], HARNESS_VAR["Codex"]),
             ("GitHub Copilot", "Copilot CLI", hs["GHCP"], HARNESS_VAR["Copilot CLI"]), ("Ollama (local)", "Qwen 3.8 and 4", f["qwen_secs"], "var(--qwen)")]
    body, ht = hbars([(n, v, c, s) for n, s, v, c in order], fmt=secs, top=24, x0=120)
    st = f["time_vs_fh"]
    note = t(0, 10, "median time of a solved day, per provider", "lbl") + t(0, ht + 10, f"Copilot CLI vs FreeHand, same provider: {pct(st['mean'] - 1)} mean, {pct(st['median'] - 1)} median", "lbl2")
    return svg(340, ht + 18, body + note, "Median time to finish a day per provider")


PROVIDER_VAR = {"Anthropic": "var(--claude)", "Azure Foundry gateway": "var(--gpt)", "GitHub Copilot": "var(--gemini)", "Ollama (local)": "var(--qwen)"}


def chart_local(f):
    sp = f["sp"]
    rows = [("Haiku 5.5", "Haiku_5_5", ""), ("Sonnet 5.5", "Sonnet_5_5", ""), ("Terra 6.1", "GPT_6_1_Terra", ""),
            ("Qwen 4", "Qwen4_35b_a3b", OLLAMA["Qwen 4"]), ("Qwen 3.8", "Qwen3_8_27b", OLLAMA["Qwen 3.8"])]
    w, x0, top, gap, bar = 340, 92, 18, 21, 11
    peak = max(v for (_, _), v in sp.items())
    sc = lambda v: v / peak * (w - x0 - 84)
    b = []
    lg = 0
    for name, color in PROVIDER_VAR.items():
        short = name.replace(" gateway", "").split(" (")[0]
        b.append(f'<rect x="{lg}" y="1" width="8" height="8" rx="1.5" fill="{color}"/>' + t(lg + 12, 9, short))
        lg += 12 + 5.3 * len(short) + 14
    for i, (name, model, sub) in enumerate(rows):
        y = top + i * gap
        vals = sorted(((v, prov) for (m, prov), v in sp.items() if m == model), reverse=True)
        b.append(t(0, y + 10, name, "val2") + (t(0, y + 20, sub, "lbl2") if sub else ""))
        for v, prov in vals:
            b.append(f'<rect x="{x0}" y="{y}" width="{sc(v):.1f}" height="{bar}" rx="2" fill="{PROVIDER_VAR[prov]}"><title>{esc(name)} on {prov}: {v:.0f} tokens per second</title></rect>')
        label = "".join(f'<tspan fill="{PROVIDER_VAR[prov]}" dx="{0 if j == 0 else 6}">{v:.0f}</tspan>' for j, (v, prov) in enumerate(reversed(vals)))
        b.append(f'<text x="{x0 + sc(vals[0][0]) + 6:.1f}" y="{y + 11}" class="val">{label}</text>')
    return svg(w, top + len(rows) * gap + 2, "".join(b), "Output tokens per second for five models, per provider")


def kpi_card(k, big, lab, sub, family=""):
    if k == "stats":
        cells = "".join(f'<div><div class="big">{esc(n)}</div><div class="lab">{esc(t)}</div></div>' for n, t in big)
        return f'<div class="card kpi stats"><div class="stat-grid">{cells}</div><div class="sub">written and spent by the agents</div></div>'
    eyebrow = "<div class=eyebrow>winner</div>" if k else ""
    link = f'<a href="{SITE}contestants/">{esc(sub)}</a>' if k else esc(sub)
    return f'<div class="card kpi {k}">{eyebrow}<div class="big">{provider_icons.icon(family) if family else ""}{esc(big)}</div><div class="lab">{esc(lab)}</div><div class="sub">{link}</div></div>'


def kpis(f):
    c, e, tt = f["counts"], f["effort"], f["extra"]
    first = c["ok"] / f["possible"]
    q38, q4 = f["local"]["Qwen3_8_27b"], f["local"]["Qwen4_35b_a3b"]
    ratios = {fam: tier_ratio(f, fam) for fam in R.LADDERS}
    wcost, wkey = f["winner"]
    wname = f"{R.model_name(wkey[1])} {wkey[2]}"
    return [
        ("", f"{first:.1%}", f"of {f['possible']:,} puzzle parts solved on the first try", f"{f['spotless']} of {f['contestants']} contestants never missed one"),
        ("", pct(e["Cost"][0]), "more cost at high effort than at low effort", f"median over 11 models, {pct(e['Output tokens'][0])} output tokens, changed {f['needed']} of {f['cases']} cases"),
        ("", f"Up to {max(ratios.values()):.0f}x", "more expensive for bigger models", f"largest vs smallest at low effort: Claude {ratios['Claude']:.0f}x, GPT {ratios['GPT']:.0f}x, Gemini {ratios['Gemini']:.0f}x"),
        ("", pct(tt[("Claude Code", "Total tokens")]), "more total tokens for Claude Code than FreeHand", f"same model and effort, Codex {pct(tt[('Codex', 'Total tokens')])}, Copilot CLI {pct(tt[('Copilot CLI', 'Total tokens')])}"),
        ("stats", [(f"{STATS['prs_merged']:,}", "PRs merged"), (f"{STATS['commits']:,}", "commits"), (f"{STATS['loc'] / 1000:.0f}k", "lines of code"), (f"{f['all_tokens'] / 1e6:.0f}M", "tokens burned")], "", ""),
        ("win", wname, f"{R.HARNESS[wkey[0]]} harness, EUR {wcost:.2f}", f"ranked 1 of {f['contestants']}, see the ranking", R.family(wkey[1])),
    ]


def cost_card(anchors=False):
    bullets = [
        "While I think it is fun letting agents work for me, it is not as much fun as solving the puzzles yourself.",
        f'In this case the provider harnesses were not needed, but did consume a lot more tokens, so it is interesting to try out a more \'lean\' harness such as <a href="{FREEHAND}">FreeHand</a>.',
        "Bigger, more intelligent models are often not needed, and only more expensive.",
        "More effort is often not needed, and only more expensive.",
    ]
    items = "".join(f"<li>{b}</li>" for b in bullets)
    return f'<div class="card text cost" id="lessons-learned"><h4>Lessons learned{anchor("lessons-learned", anchors)}</h4><p class="lead">I didn\'t get to experience the fun of solving these puzzles myself.</p><p class="lead"><b>I\'m impressed with how capable these agents were at solving these relatively hard puzzles.</b></p><ul>{items}</ul></div>'


def render(text):
    return markdown.markdown(text, extensions=["tables", "fenced_code"])


def method_parts():
    head, *sections = re.split(r"^## ", METHOD.read_text(), flags=re.M)
    title, lead = head.split("\n", 1)
    cards = []
    for i, section in enumerate(sections, 1):
        name, text = section.split("\n", 1)
        body = render(text)
        wide = " wide" if "<table" in body else ""
        cards.append(f'<section class="card mcard{wide}"><h3><span>{i:02d}</span>{esc(name)}</h3>{body}</section>')
    return title.removeprefix("# "), render(lead), f'<div class="mgrid">{"".join(cards)}</div>'


def method_sheet():
    title, lead, grid = method_parts()
    return (f'<section class="method"><header><div class="head-text"><div><div class="eyebrow"><span><a href="https://adventofcode.com/2026">advent of code 2026</a> / benchmark / method</span></div><h1>{esc(title)}</h1></div></div></header>'
            f'<div class="mlead">{lead}</div>{grid}'
            f'<div class="scene-foot" aria-hidden="true"><pre class="ascii">{A.scene_foot().html()}</pre></div>'
            f'<footer><span>Source: <a href="{REPO}/blob/main/results/method.md">method.md</a>, scripts in <a href="{REPO}/tree/main/hub">hub/</a></span>'
            f'<span>Online: <a href="{SITE}method/">{SITE.split("//")[1]}method/</a> <a class="gh" href="{REPO}" aria-label="GitHub repository">{GH_ICON}</a></span></footer></section>')


def font_face(inline=True):
    def face(name, file, weight):
        url = "data:font/woff2;base64," + base64.b64encode((OUT / "fonts" / file).read_bytes()).decode() if inline else f"fonts/{file}"
        return f"@font-face{{font-family:'{name}';font-weight:{weight};font-style:normal;src:url({url}) format('woff2')}}"
    return face("Geist", "geist-latin.woff2", "300 600") + face("Geist Mono", "geist-mono-latin.woff2", "400 500")


LAYOUT = """
.wrap { width: 210mm; height: 297mm; padding: 6mm 9mm 3mm; gap: 1mm; }
.kpis { grid-template-columns: repeat(3, 1fr); }
.kpi .big { font-size: 1.35rem; }
.charts { grid-template-columns: repeat(2, 1fr); }
.tile.wide { grid-column: span 2; }
.chart.sv { display: none; }
.chart.a4v { display: block; }
.theme-toggle { display: none; }
header h1 { font-size: 1.4rem; }
.tile { padding: 0.45rem 0.7rem 0.4rem; }
.kpi { padding: 0.45rem 0.7rem; }
.scene-head { font-size: 6.1px; display: block; margin-top: 0; }
.scene-foot { font-size: 4.9px; }
.cost ul { font-size: 0.7rem; line-height: 1.25; }
.cost p.lead { font-size: 0.8rem; margin-bottom: 0; }
.cost li { margin-bottom: 0; }
.stat-grid { grid-template-columns: repeat(4, auto); gap: 0 0.5rem; }
.kpi.stats .big { font-size: 1.1rem; }
.kpi.stats .lab { font-size: 0.6rem; white-space: nowrap; }
.kpi.stats .sub { display: none; }
"""

PAGE2 = """
.method { display: flex; flex-direction: column; gap: 2.2mm; width: 210mm; height: 297mm; padding: 7mm 9mm 4mm; overflow: hidden; break-before: page; }
.method header h1 { font-size: 1.4rem; }
.method .mgrid { gap: 2.2mm; }
.method .scene-foot { margin-top: auto; }
.method .mcard { padding: 0.4rem 0.65rem 0.45rem; }
.method .mcard p, .method .mcard li { font-size: 0.8rem; line-height: 1.38; }
.method .mcard li { margin-bottom: 0.12rem; }
.method .mcard td { font-size: 0.74rem; }
.method .mcard blockquote p { font-size: 0.76rem; }
.method .mlead p { font-size: 0.9rem; }
"""

CSS = """
:root {
  --bg: #F8F7F6; --surface: #FFFFFF; --text: #1B2629; --text2: #4A6169; --muted: #7A9099;
  --line: rgba(27,38,41,.12); --line2: rgba(27,38,41,.22); --blue: #3E77DC; --blue-light: #D6E4FA; --blue-text: #1E4A9C;
  --green: #70AE6E; --green-light: #DFF0DE; --green-text: #2D6B2B; --neutral: #ECEAE8; --amber: #d98c00; --red: #d03b3b;
  --claude: #d97757; --gpt: #10a37f; --gemini: #4285f4; --mai: #8e5cf6; --qwen: #8a8f98;
  --a-g: #4f9a4d; --a-r: #c4574d; --a-y: #d49a00; --a-o: #d97757; --a-b: #3E77DC; --a-k: #7a9099; --a-w: #5d737c;
  --glow: radial-gradient(ellipse 60% 45% at 85% 8%, rgba(150,138,124,.12), transparent 70%), radial-gradient(ellipse 55% 50% at 8% 92%, rgba(150,138,124,.09), transparent 70%);
  --sans: 'Geist', system-ui, sans-serif; --mono: 'Geist Mono', ui-monospace, monospace;
}
html[data-theme="dark"] {
  --bg: #08090c; --surface: #0f1115; --text: #e8eaee; --text2: #b0b5be; --muted: #858b96;
  --line: rgba(232,234,238,.13); --line2: rgba(232,234,238,.24); --blue: #8ba9ff; --blue-light: rgba(108,156,242,.16); --blue-text: #8ba9ff;
  --green: #9bd9a3; --green-light: rgba(141,201,139,.14); --green-text: #9bd9a3; --neutral: rgba(14,16,20,.72); --amber: #ffd873; --red: #ff7b72;
  --a-g: #5fbf63; --a-r: #ff7b72; --a-y: #ffd873; --a-o: #f0916f; --a-b: #8ba9ff; --a-k: #858b96; --a-w: #c9ced6;
  --glow: radial-gradient(ellipse 60% 45% at 85% 8%, rgba(255,255,255,.075), transparent 70%), radial-gradient(ellipse 55% 50% at 8% 92%, rgba(200,205,215,.06), transparent 70%);
  color-scheme: dark;
}
* { box-sizing: border-box; }
html { font-size: clamp(12px, 0.5vw + 7.5px, 16px); -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin: 0; background: var(--glow), var(--bg); background-attachment: fixed; color: var(--text); font-family: var(--sans); line-height: 1.45; }
.wrap { position: relative; margin: 0 auto; max-width: 1700px; padding: clamp(10px, 1.4vw, 26px); display: flex; flex-direction: column; gap: clamp(8px, 0.7vw, 16px); overflow: hidden; }
.ascii { margin: 0; font-family: var(--mono); line-height: 1.12; white-space: pre; pointer-events: none; user-select: none; }
.a-g { color: var(--a-g); } .a-r { color: var(--a-r); } .a-y { color: var(--a-y); } .a-o { color: var(--a-o); } .a-b { color: var(--a-b); } .a-k { color: var(--a-k); } .a-w { color: var(--a-w); }
.stars { position: absolute; inset: 0; font-size: clamp(8px, 0.62vw, 11px); opacity: .5; z-index: 0; }
.scene-head { flex: none; font-size: clamp(7px, 0.62vw, 10px); opacity: .95; }
.scene-foot { flex: none; display: flex; justify-content: center; overflow: hidden; font-size: 7.5px; opacity: .95; margin-top: -2px; }
.wrap > *:not(.stars):not(.theme-toggle) { position: relative; z-index: 1; }
header { display: flex; justify-content: space-between; align-items: flex-end; gap: 1rem; }
.head-text { display: flex; flex-direction: column; gap: 0.5rem; }
header h1 { margin: 0; font-size: clamp(1.4rem, 1.2vw + 0.9rem, 2.1rem); font-weight: 600; letter-spacing: -0.02em; line-height: 1.15; }
header .eyebrow a { color: inherit; text-decoration: underline; text-underline-offset: 2px; }
header .eyebrow a:hover { color: var(--blue); }
header .eyebrow { font-family: var(--mono); font-size: 0.78rem; color: var(--muted); margin-bottom: 0.3rem; letter-spacing: .02em; display: flex; align-items: center; gap: 0.8rem; flex-wrap: wrap; }
.pill { font-family: var(--mono); font-size: 0.72rem; padding: 0.15rem 0.6rem; border-radius: 99px; background: var(--blue-light); color: var(--blue-text); border: 1px solid var(--line); white-space: nowrap; }
.card { background: color-mix(in srgb, var(--surface) 86%, transparent); border: 1px solid var(--line); border-radius: 8px; }
.kpis { display: grid; grid-template-columns: repeat(6, 1fr); gap: inherit; }
.kpi { padding: 0.55rem 0.8rem; display: flex; flex-direction: column; gap: 0.1rem; min-width: 0; }
.kpi .big { font-size: clamp(1.4rem, 1vw + 0.9rem, 2rem); font-weight: 600; letter-spacing: -0.03em; color: var(--blue); line-height: 1.1; white-space: nowrap; }
.kpi .lab { font-size: 0.8rem; font-weight: 500; line-height: 1.25; }
.kpi .sub { font-size: 0.7rem; color: var(--muted); line-height: 1.3; }
.charts { display: grid; grid-template-columns: repeat(4, 1fr); gap: inherit; }
.tile { padding: 0.55rem 0.8rem 0.45rem; min-width: 0; display: flex; flex-direction: column; }
.tile.wide { grid-column: span 2; }
.tile h3 { margin: 0; font-size: 0.86rem; font-weight: 600; letter-spacing: -0.01em; }
.tile h3 span { font-family: var(--mono); color: var(--muted); font-weight: 500; margin-right: 0.35rem; }
.tile p { margin: 0.1rem 0 0.35rem; font-size: 0.72rem; color: var(--text2); line-height: 1.35; }
.chart { width: 100%; height: auto; display: block; margin-block: auto; }
.chart.a4v { display: none; }
.lbl { fill: var(--muted); font: 400 8.6px var(--mono); }
.lbl2 { fill: var(--muted); font: 400 7.6px var(--mono); }
.val { fill: var(--text); font: 600 10px var(--sans); }
.val2 { fill: var(--text2); font: 500 9.6px var(--sans); }
.val3 { fill: var(--text2); font: 500 8.4px var(--mono); }
.val3.red { fill: var(--red); font-weight: 600; }
.grid { stroke: var(--line); stroke-width: 1; }
.axis { stroke: var(--line2); stroke-width: 1; }
.whisk { stroke: var(--line2); stroke-width: 1.4; }
.text { padding: 0.55rem 0.8rem; }
.text h4, .kpi .eyebrow { margin: 0 0 0.25rem; font-family: var(--mono); font-size: 0.74rem; font-weight: 500; color: var(--blue); text-transform: uppercase; letter-spacing: .06em; }
.kpi.win { border-color: var(--amber); }
.aside h5.red { margin-top: 0.7rem; color: var(--red); }
.aside ul.small { font-size: 0.68rem; color: var(--muted); line-height: 1.35; }
.kpi.stats { justify-content: center; gap: 0.4rem; }
.stat-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 0.35rem 0.8rem; }
.kpi.stats .big { font-size: clamp(1.1rem, 0.6vw + 0.8rem, 1.5rem); }
.kpi.stats .lab { font-size: 0.74rem; font-weight: 400; color: var(--text2); }
.kpi.win .eyebrow { margin: 0; color: var(--amber); }
.kpi.win .big { color: var(--amber); }
.kpi .big .prov { display: inline-flex; vertical-align: -0.08em; margin-right: 0.4rem; }
.kpi .big .prov svg { width: 0.85em; height: 0.85em; }
.text p.lead { margin: 0 0 0.3rem; font-size: 0.9rem; font-weight: 500; color: var(--text); }
.cost ul { margin: 0; padding-left: 1.1rem; columns: 2; column-gap: 2rem; font-size: 0.8rem; color: var(--text2); line-height: 1.45; }
.cost li { break-inside: avoid; margin-bottom: 0.2rem; }
.formula { font-family: var(--mono); font-size: 0.8rem; color: var(--text); display: flex; flex-direction: column; gap: 0.2rem; }
.fn { font-size: 0.66rem; color: var(--muted); max-width: 62rem; }
.tile p a, .cost a { color: var(--blue); text-decoration: none; border-bottom: 1px dotted var(--blue); }
.tile p.note { margin: -0.2rem 0 0.35rem; font-size: 0.66rem; color: var(--muted); font-family: var(--mono); }
.split { display: grid; grid-template-columns: 1.75fr 1fr; gap: 1rem; align-items: center; margin-block: auto; }
.split .chart { margin-block: 0; }
.aside h5 { margin: 0 0 0.25rem; font-family: var(--mono); font-size: 0.7rem; font-weight: 500; color: var(--blue); text-transform: uppercase; letter-spacing: .06em; }
.aside ul { margin: 0; padding-left: 1rem; font-size: 0.76rem; color: var(--text2); line-height: 1.4; }
.aside li { margin-bottom: 0.25rem; }
.aside b { color: var(--text); font-weight: 600; }
.aside p.note { margin: 0.4rem 0 0; }
footer { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 0.3rem 1.5rem; font-family: var(--mono); font-size: 0.68rem; color: var(--muted); }
footer a { color: var(--blue); text-decoration: none; }
footer .gh { margin-left: 0.2rem; }
.gh-icon { width: 1.15em; height: 1.15em; vertical-align: -0.2em; }
.theme-toggle { font: 500 0.72rem var(--mono); color: var(--text2); background: var(--surface); border: 1px solid var(--line2); cursor: pointer; }
@media (max-width: 1180px) { .kpis { grid-template-columns: repeat(3, 1fr); } .charts { grid-template-columns: repeat(2, 1fr); } .scene-head { display: none; } }
@media (max-width: 720px) { .kpis { grid-template-columns: repeat(2, 1fr); } .charts { grid-template-columns: 1fr; } .tile.wide { grid-column: auto; } .split { grid-template-columns: 1fr; } .cost ul { columns: 1; } }
.method { display: none; }
.mlead p { margin: 0; max-width: 62rem; font-size: 0.9rem; color: var(--text2); }
.mlead code, .mcard code { font-family: var(--mono); font-size: 0.92em; padding: 0 0.25em; border-radius: 3px; background: var(--blue-light); color: var(--blue-text); }
.mgrid { display: grid; grid-template-columns: repeat(2, 1fr); gap: clamp(8px, 0.7vw, 16px); align-items: stretch; }
.mcard { padding: 0.55rem 0.8rem 0.6rem; min-width: 0; }
.mcard.wide { grid-column: span 2; }
.mcard h3 { margin: 0 0 0.3rem; font-size: 0.86rem; font-weight: 600; letter-spacing: -0.01em; }
.mcard h3 span { font-family: var(--mono); color: var(--muted); font-weight: 500; margin-right: 0.35rem; }
.mcard p { margin: 0 0 0.35rem; }
.mcard p, .mcard li { font-size: 0.78rem; color: var(--text2); line-height: 1.45; }
.mcard ul, .mcard ol { margin: 0 0 0.2rem; padding-left: 1.1rem; }
.mcard li { margin-bottom: 0.25rem; }
.mcard b, .mcard strong { color: var(--text); font-weight: 600; }
.mcard a { color: var(--blue); text-decoration: none; border-bottom: 1px dotted var(--blue); }
.mcard blockquote { margin: 0 0 0.4rem; padding: 0.3rem 0.7rem; border-left: 2px solid var(--blue); background: var(--neutral); }
.mcard blockquote p { margin: 0; font-size: 0.74rem; }
.mcard table { width: 100%; border-collapse: collapse; }
.mcard th { padding: 0 0.6rem 0.3rem 0; text-align: left; font: 500 0.66rem var(--mono); text-transform: uppercase; letter-spacing: .06em; color: var(--blue); border-bottom: 1px solid var(--line2); }
.mcard td { padding: 0.28rem 0.6rem 0.28rem 0; vertical-align: top; font-size: 0.74rem; color: var(--text2); border-bottom: 1px solid var(--line); }
.mcard tr:last-child td { border-bottom: 0; }
@media screen and (max-width: 900px) { html:not(.p2) .mgrid { grid-template-columns: 1fr; } html:not(.p2) .mcard.wide { grid-column: auto; } }
@page { size: A4; margin: 0; }
html.a4, html.p2 { font-size: 10px; }
html.a4 body, html.p2 body { background: var(--bg); }
html.a4 { LAYOUT }
html.p2 { LAYOUT PAGE2 }
html.p2 .wrap { display: none; }
@media print { html { font-size: 10px; } body { background: var(--bg); } html { LAYOUT PAGE2 } }
"""

def css():
    return CSS.replace("LAYOUT", LAYOUT).replace("PAGE2", PAGE2)


JS = """
(() => {
  const root = document.documentElement, flags = location.hash.slice(1).split(",");
  const saved = (() => { try { return localStorage.getItem("onepager-theme"); } catch (e) { return null; } })();
  const dark = flags.includes("dark") || (!flags.includes("light") && (saved ? saved === "dark" : matchMedia("(prefers-color-scheme: dark)").matches));
  if (dark) root.dataset.theme = "dark";
  if (flags.includes("a4")) root.classList.add("a4");
  if (flags.includes("p2")) root.classList.add("p2");
  addEventListener("load", () => { const w = document.querySelector(flags.includes("p2") ? ".method" : ".wrap"); root.dataset.h = document.body.scrollHeight; root.dataset.over = w.scrollHeight - w.clientHeight; });
  document.querySelector(".theme-toggle").addEventListener("click", () => {
    const next = root.dataset.theme === "dark" ? "light" : "dark";
    if (next === "dark") root.dataset.theme = "dark"; else delete root.dataset.theme;
    try { localStorage.setItem("onepager-theme", next); } catch (e) {}
  });
})();
"""


def anchor(slug, anchors):
    return f'<a class="headerlink" href="#{slug}" title="Link to this section">#</a>' if anchors else ""


def tile(num, slug, title, sub, body, wide=False, note="", anchors=False):
    extra = f'<p class="note">{note}</p>' if note else ""
    return f'<section class="card tile{" wide" if wide else ""}" id="{slug}"><h3><span>{num}</span>{esc(title)}{anchor(slug, anchors)}</h3><p>{sub}</p>{extra}{body}</section>'


def body(toggle=True, footer=True, anchors=False):
    f = facts()
    q38, q4 = f["local"]["Qwen3_8_27b"], f["local"]["Qwen4_35b_a3b"]
    hard = ", ".join(map(str, f["hard"][:-1])) + f" and {f['hard'][-1]}"
    cost_body = f'<div class="split">{chart_cost(f)}{cost_aside(f)}</div>'
    t = partial(tile, anchors=anchors)
    tiles = [
        t("01", "solved-everything", "Most contestants solved every puzzle", "Hosted contestants, one dot each, parts solved within 3 attempts. More expensive runs were mostly not needed.", both(chart_saturation, f)),
        t("02", "effort", "Effort costs extra, but was rarely needed here", f"Median extra per run, whisker is the range over 11 models. Needed in {f['needed']} of {f['cases']} cases, a case is one part for one harness and model.", both(chart_effort, f)),
        t("03", "model-size", "Bigger models cost far more", "Cost of solving all 12 days, one bar per hosted model, the mean of its low and high effort.", cost_body, wide=True),
        t("04", "hard-days", f"Four days were significantly harder: {hard}", "Agent performance per day. The number is how many of the 48 contestants missed.", chart_days(f)),
        t("05", "harnesses", "Harnesses increase token usage", f'Extra total tokens vs <a href="{FREEHAND}">FreeHand</a>, same model and effort.', chart_bloat(f), note="Compared to a default stock harness."),
        t("06", "speed", "Provider inference speed determines the pace", "Copilot CLI and FreeHand share a provider, and a pace. Local Qwen is far slower.", chart_time(f)),
        t("07", "local-models", "Local models get there, slowly", f"Output tokens per second, a small snippet of the provider speeds (the full table is on the <a href=\"{SITE}speed/\">Speed page</a>). Qwen ran with ollama serve on a MacBook M5 Pro, 64 GB: a solved day takes {secs(q4['median_s'])} on Qwen 4, {secs(q38['median_s'])} on Qwen 3.8.", chart_local(f)),
    ]
    cards = "".join(kpi_card(*c) for c in kpis(f))
    formula = (f'<div class="formula">4 harnesses x {f["models"]} models x 2 effort levels (low, high) = {f["contestants"]} agent contestants*'
               '<span class="fn">* Not every combination ran: a selection was made by compatibility and availability.</span></div>')
    src = ", ".join(f'<a href="{SITE}{n.lower()}/">{n}</a>' for n in ("Runs", "Attempts", "Speed"))
    foot = (f'<footer><span>Source: the {src} tables. Costs are list prices, local models are free.</span>'
            f'<span>Full report: <a href="{SITE}">{SITE.split("//")[1].rstrip("/")}</a> <a class="gh" href="{REPO}" aria-label="GitHub repository">{GH_ICON}</a></span></footer>') if footer else ""
    button = ' <button class="theme-toggle pill" type="button">light / dark</button>' if toggle else ""
    return f"""<div class="wrap">
<pre class="ascii stars" aria-hidden="true">{A.starfield().html()}</pre>
<header>
<div class="head-text"><div><div class="eyebrow"><span><a href="https://adventofcode.com/2026">advent of code 2026</a> / benchmark / 12 days, {f['runs']} runs, 3 attempts per part</span>{button}</div><h1>{TITLE}</h1></div>
{formula}</div>
<pre class="ascii scene-head" aria-hidden="true">{A.scene_head().html()}</pre>
</header>
<div class="kpis">{cards}</div>
<div class="charts">{''.join(tiles)}</div>
{cost_card(anchors)}
<div class="scene-foot" aria-hidden="true"><pre class="ascii">{A.scene_foot().html()}</pre></div>
{foot}
</div>"""


OG = (1200, 630)
OG_CSS = """
html, body { margin: 0; width: 1200px; height: 630px; overflow: hidden; }
.og { position: relative; width: 1200px; height: 630px; padding: 48px 56px 0; display: flex; flex-direction: column; gap: 22px; }
.og .eyebrow { font-family: var(--mono); font-size: 20px; color: var(--muted); letter-spacing: .02em; }
.og h1 { margin: 10px 0 0; font-size: 62px; font-weight: 600; letter-spacing: -0.03em; line-height: 1.08; max-width: 800px; }
.og .top { display: flex; justify-content: space-between; align-items: flex-start; }
.og .scene-head { font-size: 11px; margin-top: 8px; }
.og .kpis { grid-template-columns: repeat(3, 1fr); gap: 16px; }
.og .kpi { padding: 14px 20px; gap: 4px; }
.og .kpi .big { font-size: 40px; }
.og .kpi .lab { font-size: 17px; }
.og .kpi .sub { font-size: 14px; }
.og .scene-foot { position: absolute; left: 0; right: 0; bottom: 0; font-size: 9px; margin: 0; }
.og .url { position: absolute; right: 56px; bottom: 110px; font-family: var(--mono); font-size: 18px; color: var(--muted); }
html[data-theme="light"] .og a { color: var(--blue); }
"""


def og_card(theme="dark", portrait=False):
    f = facts()
    cards = "".join(kpi_card(*kpis(f)[i]) for i in (0, 2, 5))
    return f"""<!DOCTYPE html>
<html lang="en" data-theme="{theme}">
<head>
<meta charset="utf-8">
<style>{font_face()}{css()}{OG_CSS}{PORTRAIT_CSS if portrait else ''}</style>
</head>
<body>
<div class="og{' portrait' if portrait else ''}">
<pre class="ascii stars" aria-hidden="true">{A.starfield(w=220, h=140 if portrait else 70).html()}</pre>
<div class="top"><div><div class="eyebrow">advent of code 2026 / benchmark / 12 days, {f['runs']} runs</div><h1>{TITLE}</h1></div>
<pre class="ascii scene-head" aria-hidden="true">{A.scene_head().html()}</pre></div>
<div class="kpis">{cards}</div>
<div class="url">{SITE.split("//")[1].rstrip("/")}</div>
<div class="scene-foot" aria-hidden="true"><pre class="ascii">{A.scene_foot().html()}</pre></div>
</div>
{PORTRAIT_JS if portrait else ''}
</body>
</html>
"""


PODIUM_CSS = """
.og h1.short { font-size: 40px; max-width: none; white-space: nowrap; }
.og .scene-head.small { font-size: 8px; }
.pods { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; position: relative; z-index: 1; }
.pod { padding: 16px 22px 0; display: flex; flex-direction: column; overflow: hidden; }
.og .url.pod-url { bottom: 98px; }
.pod h4 { margin: 0; font-family: var(--mono); font-size: 15px; font-weight: 500; color: var(--amber); text-transform: uppercase; letter-spacing: .06em; }
.pod .note { margin: 2px 0 10px; font-size: 14px; color: var(--muted); }
.steps { display: grid; grid-template-columns: 1fr 1.1fr 1fr; gap: 10px; align-items: end; }
.step { display: flex; flex-direction: column; align-items: center; text-align: center; gap: 2px; }
.step .who { font-size: 19px; font-weight: 600; letter-spacing: -0.01em; white-space: nowrap; display: flex; align-items: center; gap: 6px; }
.step .who .prov svg { width: 18px; height: 18px; display: block; }
.step .harness { font-family: var(--mono); font-size: 13px; color: var(--muted); }
.step .val { white-space: nowrap; font-size: 24px; font-weight: 600; letter-spacing: -0.02em; color: var(--blue); margin: 4px 0 8px; }
.step .block { width: 100%; border-radius: 6px 6px 0 0; display: flex; justify-content: center; padding-top: 8px; font-family: var(--mono); font-size: 24px; font-weight: 600; color: #08090c; }
.step.p1 .block { height: 136px; background: var(--amber); }
.step.p2 .block { height: 100px; background: #c9ced6; }
.step.p3 .block { height: 70px; background: #d0905e; }
.step.p1 .val { color: var(--amber); font-size: 28px; }
"""


PORTRAIT = (1080, 1350)
PORTRAIT_JS = "<script>document.fonts.ready.then(() => { document.body.dataset.h = Math.ceil(document.querySelector('.og .scene-foot').getBoundingClientRect().bottom); });</script>"
PORTRAIT_CSS = """
html, body { width: 1080px; height: auto; }
.og.portrait { width: 1080px; height: auto; padding: 56px 60px 0; gap: 30px; }
.portrait .top { flex-direction: column-reverse; align-items: stretch; gap: 20px; }
.portrait .scene-head, .portrait .scene-head.small { display: block; font-size: 15px; align-self: center; }
.portrait .eyebrow { font-size: 22px; }
.portrait h1, .portrait h1.short { font-size: 72px; max-width: none; white-space: normal; }
.portrait .kpis { grid-template-columns: 1fr 1fr; gap: 20px; }
.portrait .kpi.win { grid-column: 1 / -1; }
.portrait .kpi { padding: 26px 30px; gap: 8px; }
.portrait .kpi .big { font-size: 52px; }
.portrait .kpi.win .big { font-size: 64px; }
.portrait .kpi .lab { font-size: 22px; }
.portrait .kpi .sub { font-size: 17px; }
.portrait .url, .portrait .url.pod-url { position: static; text-align: center; font-size: 22px; margin-top: 4px; }
.portrait .scene-foot { position: static; font-size: 10px; margin: 0 -60px; }
.portrait .pods { grid-template-columns: 1fr; gap: 24px; }
.portrait .pod { padding: 20px 28px 0; }
.portrait .pod h4 { font-size: 20px; }
.portrait .pod .note { font-size: 17px; margin-bottom: 14px; }
.portrait .step .who { font-size: 25px; }
.portrait .step .who .prov svg { width: 24px; height: 24px; }
.portrait .step .harness { font-size: 16px; }
.portrait .step .val { font-size: 30px; }
.portrait .step.p1 .val { font-size: 36px; }
.portrait .step.p1 .block { height: 104px; }
.portrait .step.p2 .block { height: 74px; }
.portrait .step.p3 .block { height: 50px; }
"""


def podium(title, note, top3, fmt):
    steps = []
    for place in (2, 1, 3):
        key, val = top3[place - 1]
        fam = R.family(key[1])
        steps.append(f'<div class="step p{place}"><div class="who" style="color:{FAMILY_VAR[fam]}">{provider_icons.icon(fam)}{esc(R.model_name(key[1]))} {esc(key[2])}</div>'
                     f'<div class="harness">{esc(R.HARNESS[key[0]])}</div><div class="val">{esc(fmt(val))}</div><div class="block">{place}</div></div>')
    return f'<div class="card pod"><h4>{esc(title)}</h4><p class="note">{esc(note)}</p><div class="steps">{"".join(steps)}</div></div>'


def podium_card(theme="dark", portrait=False):
    f = facts()
    done = [(k, R.sums(d)) for k, d in f["groups"].items() if len(d) == R.DAYS and R.sums(d)["solved"] == R.sums(d)["possible"]]
    parts = int(done[0][1]["possible"])
    cost = sorted(((k, s["cost"] / parts) for k, s in done), key=lambda r: r[1])[:3]
    tokens = sorted(((k, s["total"] / parts) for k, s in done), key=lambda r: r[1])[:3]
    note = f"per puzzle part, of the {len(done)} contestants that solved all {parts}"
    pods = (podium("Cheapest per task", note, cost, lambda v: f"EUR {v:.4f}")
            + podium("Fewest tokens per task", note, tokens, lambda v: f"{v / 1000:.0f}k tokens"))
    return f"""<!DOCTYPE html>
<html lang="en" data-theme="{theme}">
<head>
<meta charset="utf-8">
<style>{font_face()}{css()}{OG_CSS}{PODIUM_CSS}{PORTRAIT_CSS if portrait else ''}</style>
</head>
<body>
<div class="og{' portrait' if portrait else ''}">
<pre class="ascii stars" aria-hidden="true">{A.starfield(w=220, h=140 if portrait else 70).html()}</pre>
<div class="top"><div><div class="eyebrow">advent of code 2026 / benchmark / {f['contestants']} agent contestants</div><h1 class="short">Who solved every puzzle most efficiently?</h1></div>
<pre class="ascii scene-head small" aria-hidden="true">{A.scene_head().html()}</pre></div>
<div class="pods">{pods}</div>
<div class="url pod-url">{SITE.split("//")[1].rstrip("/")}</div>
<div class="scene-foot" aria-hidden="true"><pre class="ascii">{A.scene_foot().html()}</pre></div>
</div>
{PORTRAIT_JS if portrait else ''}
</body>
</html>
"""


def export_social():
    card, browser = OUT / "card.html", chrome()
    for name, make in (("og", og_card), ("podium", podium_card)):
        for theme in ("light", "dark"):
            card.write_text(make(theme))
            shoot(browser, card.as_uri(), OUT / f"{name}-{theme}.png", OG)
            card.write_text(make(theme, portrait=True))
            shoot(browser, card.as_uri(), OUT / f"{name}-portrait-{theme}.png", (PORTRAIT[0], page_height(browser, card.as_uri(), PORTRAIT)))
    card.unlink()


def build():
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{TITLE}</title>
<style>{font_face()}{css()}</style>
</head>
<body>
{body()}
{method_sheet()}
<script>{JS}</script>
</body>
</html>
"""
    OUT.mkdir(exist_ok=True)
    (HERE / "onepager.html").write_text(doc)
    return HERE / "onepager.html"


def chrome():
    found = sorted((Path.home() / ".cache/puppeteer/chrome").glob("*/chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing"))
    if not found:
        sys.exit("No Chrome found, install one with puppeteer or edit chrome() in onepager.py")
    return str(found[-1])


def shoot(browser, url, out, size, scale=2):
    subprocess.run([browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-sandbox", f"--window-size={size[0]},{size[1]}",
                    f"--force-device-scale-factor={scale}", "--virtual-time-budget=2000", f"--screenshot={out}", url], check=True, capture_output=True)


def page_height(browser, url, size):
    dom = subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-sandbox", f"--window-size={size[0]},{size[1]}", "--virtual-time-budget=2000", "--dump-dom", url], check=True, capture_output=True, text=True).stdout
    return int(re.search(r'data-h="(\d+)"', dom).group(1))


def export(page):
    browser, url = chrome(), page.as_uri()
    screen = (SCREEN[0], max(SCREEN[1], page_height(browser, f"{url}#dark", SCREEN)))
    for theme in ("light", "dark"):
        shoot(browser, f"{url}#{theme}", OUT / f"screen-{theme}.png", screen)
        shoot(browser, f"{url}#{theme},a4", OUT / f"a4-{theme}.png", A4)
        shoot(browser, f"{url}#{theme},p2", OUT / f"a4-method-{theme}.png", A4)
        subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-sandbox", "--no-pdf-header-footer", f"--print-to-pdf={OUT / f'a4-{theme}.pdf'}", f"{url}#{theme}"], check=True, capture_output=True)


def export_og():
    card = OUT / "og.html"
    card.write_text(og_card())
    shoot(chrome(), card.as_uri(), HERE / "web/docs/og.png", OG, scale=1)
    card.unlink()


def main():
    page = build()
    print(f"wrote {page}")
    if "--og" in sys.argv:
        export_og()
        print("exported results/web/docs/og.png")
    if "--social" in sys.argv:
        export_social()
        print(f"exported the og and podium cards to {OUT}")
    if "--export" in sys.argv:
        export(page)
        print(f"exported PNG and PDF to {OUT}")


if __name__ == "__main__":
    main()
