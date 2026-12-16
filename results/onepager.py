# /// script
# requires-python = ">=3.12"
# dependencies = ["altair>=5.4", "vl-convert-python>=1.7"]
# ///
"""One-page summary of the benchmark: results/onepager.html, and with --export a PDF and PNG previews.

The HTML is self-contained and responsive on screen, and prints as one A4 page.
Open it with #dark or #light to force a theme, and #a4 to preview the print layout on screen.

Usage: uv run results/onepager.py [--export]
"""

import base64
import html
import math
import statistics
import subprocess
import sys
from pathlib import Path

import ascii_art as A
import report as R

HERE = Path(__file__).resolve().parent
OUT = HERE / "onepager"
SCREEN = (1512, 900)
A4 = (794, 1123)

FAMILY_VAR = {"Claude": "var(--claude)", "GPT": "var(--gpt)", "Gemini": "var(--gemini)", "MAI": "var(--mai)"}
HARNESS_VAR = {"Claude Code": "var(--claude)", "Codex": "var(--gpt)", "Copilot CLI": "var(--gemini)", "FreeHand": "var(--amber)"}


def esc(s):
    return html.escape(str(s))


def t(x, y, s, cls="lbl", anchor="start", extra=""):
    return f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" text-anchor="{anchor}" {extra}>{esc(s)}</text>'


def svg(w, h, body, label):
    return f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}" class="chart">{body}</svg>'


def pct(x):
    return f"{x:+.0%}"


def secs(s):
    return f"{s / 60:.1f} min" if s >= 90 else f"{s:.0f} s"


def facts():
    g = R.contestants()
    pairs = R.matchups(g)
    speed = R.speed_rows()
    counts = R.part_counts(g)
    possible = sum(counts.values())
    by_model = {}
    for k, d in g.items():
        flaws = by_model.setdefault(k[1], [0, 0])
        flaws[1] += 1
        flaws[0] += not R.spotless(d)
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
    sat = R.saturation_rows(g)
    spot = [k for k, d in g.items() if R.spotless(d)]
    perfect_hosted = sorted((R.sums(g[k])["cost"], R.label(k)) for k in spot if R.family(k[1]) != "Qwen")
    return {
        "groups": g, "counts": counts, "possible": possible, "spotless": len(spot), "contestants": len(g), "runs": sum(map(len, g.values())),
        "models": len(by_model), "flawless_models": sum(1 for f, _ in by_model.values() if not f), "effort": effort, "needed": sum(map(len, worse.values())), "cases": R.matched_cases(g),
        "tiers": tiers, "miss": miss, "out": {o["day"]: o["tokens"] for o in outs}, "extra": extra,
        "hosted_secs": R.hosted_day_seconds(g), "hosted_all": R.hosted_day_seconds_all(g), "local": local, "sp": sp, "sat": sat,
        "perfect_hosted": perfect_hosted, "wins": (sum(p["freehand"] < p["vendor"] for p in pairs), len(pairs)),
        "time_vs_fh": tst,
        "n_hosted": sum(R.family(k[1]) != "Qwen" for k in g), "hard": sorted(d for d, n in miss.items() if n),
    }


def tier_cost(f, model, level):
    return next(r for r in f["tiers"] if r["model"] == R.model_name(model) and r["level"] == level)


def tier_ratio(f, fam, level="low", top_level="low"):
    ms = R.LADDERS[fam]
    return tier_cost(f, ms[-1], top_level)["cost"] / tier_cost(f, ms[0], level)["cost"]


def small_share(f, ms):
    rows = [r for m in ms for r in f["tiers"] if r["model"] == R.model_name(m)]
    return sum(r["solved"] for r in rows) / sum(r["possible"] for r in rows)


def chart_saturation(f):
    w, h, x0, x1, y0, y1 = 340, 132, 34, 326, 22, 96
    lx = lambda c: x0 + (math.log10(c) - math.log10(0.05)) / (math.log10(10) - math.log10(0.05)) * (x1 - x0)
    ly = lambda v: y1 - (v - 0.8) / 0.2 * (y1 - y0)
    b = []
    for v in (0.8, 0.9, 1.0):
        b.append(f'<line x1="{x0}" x2="{x1}" y1="{ly(v):.1f}" y2="{ly(v):.1f}" class="grid"/>' + t(x0 - 5, ly(v) + 3, f"{v:.0%}", "lbl", "end"))
    for c in (0.1, 1, 10):
        b.append(f'<line x1="{lx(c):.1f}" x2="{lx(c):.1f}" y1="{y0}" y2="{y1}" class="grid"/>' + t(lx(c) if c < 10 else x1, y1 + 12, f"EUR {c:g}", "lbl", "middle" if c < 10 else "end"))
    for r in f["sat"]:
        b.append(f'<circle cx="{lx(r["cost"]):.1f}" cy="{ly(r["first"]):.1f}" r="3.4" fill="{FAMILY_VAR[r["family"]]}" opacity=".78"><title>{esc(r["label"])}</title></circle>')
    lg = x0
    for fam in FAMILY_VAR:
        b.append(f'<circle cx="{lg + 3}" cy="8" r="3.2" fill="{FAMILY_VAR[fam]}"/>' + t(lg + 9, 11, fam))
        lg += 58
    b.append(t(x0, y1 + 24, "cost of all 12 days, log scale", "lbl", "start"))
    return svg(w, h, "".join(b), "First-try share against cost per hosted contestant")


def chart_effort(f):
    w, h, x0, x1, top = 340, 132, 98, 300, 10
    scale = lambda v: x0 + v / 2.9 * (x1 - x0)
    b = []
    for v in (0, 1, 2):
        b.append(f'<line x1="{scale(v):.1f}" x2="{scale(v):.1f}" y1="{top - 6}" y2="108" class="grid"/>' + t(scale(v), 124, f"+{v * 100}%", "lbl", "middle"))
    for i, (name, (med, lo, hi)) in enumerate(f["effort"].items()):
        y = top + 14 + i * 30
        b.append(t(0, y + 4, name, "val2") + f'<line x1="{scale(lo):.1f}" x2="{scale(hi):.1f}" y1="{y}" y2="{y}" class="whisk"/>')
        b.append(f'<line x1="{scale(lo):.1f}" x2="{scale(lo):.1f}" y1="{y - 4}" y2="{y + 4}" class="whisk"/><line x1="{scale(hi):.1f}" x2="{scale(hi):.1f}" y1="{y - 4}" y2="{y + 4}" class="whisk"/>')
        b.append(f'<rect x="{x0}" y="{y - 7}" width="{scale(med) - x0:.1f}" height="14" rx="2" fill="var(--blue)" opacity=".9"/>')
        b.append(t(scale(hi) + 6, y + 4, pct(med), "val"))
    return svg(w, h, "".join(b), "Median extra cost and tokens for high against low effort, with the range over 11 models")


def chart_tier(f):
    w, h, base, top = 340, 132, 100, 36
    peak = max(r["cost"] for r in f["tiers"] if r["family"] in ("Claude", "GPT"))
    sc = lambda v: v / peak * (base - top)
    b = [f'<line x1="14" x2="334" y1="{base}" y2="{base}" class="axis"/>']
    names = ["Small", "Mid", "Large"]
    for i, name in enumerate(names):
        cx = 14 + 320 / 3 * (i + 0.5)
        for j, fam in enumerate(("Claude", "GPT")):
            m = R.LADDERS[fam][i]
            lo, hi = tier_cost(f, m, "low")["cost"], tier_cost(f, m, "high")["cost"]
            x = cx - 36 + j * 38
            b.append(f'<rect x="{x:.1f}" y="{base - sc(hi):.1f}" width="32" height="{sc(hi):.1f}" fill="{FAMILY_VAR[fam]}" opacity=".35"><title>{R.model_name(m)} high {hi:.2f}</title></rect>')
            b.append(f'<rect x="{x:.1f}" y="{base - sc(lo):.1f}" width="32" height="{max(sc(lo), 1.5):.1f}" fill="{FAMILY_VAR[fam]}"><title>{R.model_name(m)} low {lo:.2f}</title></rect>')
            b.append(t(x + 16, base - sc(hi) - 4, f"{hi:.2f}", "val3", "middle"))
            b.append(t(x + 16, base + 22, R.model_name(m).split()[0], "lbl2", "middle"))
        b.append(t(cx, base + 12, name, "lbl", "middle"))
    b.append(f'<rect x="14" y="2" width="8" height="8" fill="var(--text2)"/>' + t(26, 10, "low effort") + f'<rect x="84" y="2" width="8" height="8" fill="var(--text2)" opacity=".35"/>' + t(96, 10, "extra for high") + t(334, 10, "EUR for all 12 days", "lbl", "end"))
    return svg(w, h, "".join(b), "Cost of all 12 days per model tier, low and high effort")


def chart_days(f):
    w, h, base, top = 340, 132, 96, 28
    peak = 14000
    b = [f'<line x1="14" x2="334" y1="{base}" y2="{base}" class="axis"/>']
    step = 320 / R.DAYS
    for d in range(1, R.DAYS + 1):
        x = 14 + step * (d - 1) + 3
        hard = f["miss"][d] > 0
        bh = f["out"][d] / peak * (base - top)
        b.append(f'<rect x="{x:.1f}" y="{base - bh:.1f}" width="{step - 6:.1f}" height="{bh:.1f}" rx="1.5" fill="{"var(--red)" if hard else "var(--blue)"}" opacity="{.95 if hard else .55}"><title>Day {d}: median {f["out"][d] / 1000:.1f}k output tokens, {f["miss"][d]} of 48 runs missed</title></rect>')
        b.append(t(x + (step - 6) / 2, base + 12, str(d), "lbl", "middle"))
        if hard:
            b.append(t(x + (step - 6) / 2, base - bh - 4, str(f["miss"][d]), "val3 red", "middle"))
    b.append(f'<rect x="14" y="2" width="8" height="8" fill="var(--blue)" opacity=".55"/>' + t(26, 10, "median output tokens") + f'<rect x="150" y="2" width="8" height="8" fill="var(--red)"/>' + t(162, 10, "runs that missed, of 48"))
    b.append(t(334, base + 26, "day", "lbl", "end"))
    return svg(w, h, "".join(b), "Median output tokens per day, with the number of runs that retried or failed")


def hbars(rows, w=340, x0=92, fmt=str, top=10, gap=26, bar=12):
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
    body, ht = hbars(rows, fmt=pct, top=24)
    calls = "  ".join(f"{n.split()[0]} {pct(f['extra'][(n, 'Model calls')])}" for n in order)
    note = t(0, 10, "extra total tokens vs FreeHand, same model and effort", "lbl") + t(0, ht + 10, "model calls: " + calls, "lbl2")
    return svg(340, ht + 18, body + note, "Extra total tokens of vendor harnesses against FreeHand")


def chart_time(f):
    hs = f["hosted_secs"]
    order = [("Claude Code", "CC", "Anthropic"), ("Codex", "CDX", "Foundry gateway"), ("Copilot CLI", "GHCP", "GitHub Copilot")]
    rows = [(n, hs[k], HARNESS_VAR[n], p) for n, k, p in order]
    body, ht = hbars(rows, fmt=secs, top=24)
    st = f["time_vs_fh"]
    note = t(0, 10, "median time of a solved day, hosted models", "lbl") + t(0, ht + 10, f"Copilot CLI vs FreeHand, same provider: {pct(st['mean'] - 1)} mean, {pct(st['median'] - 1)} median", "lbl2")
    return svg(340, ht + 18, body + note, "Median time to finish a day per harness")


def chart_local(f):
    q38, q4 = f["local"]["Qwen3_8_27b"], f["local"]["Qwen4_35b_a3b"]
    sp = f["sp"]
    speed_rows = [("Haiku 5.5", sp[("Haiku_5_5", "Anthropic")], "var(--claude)", "hosted, fastest"), ("Sol 6.2", sp[("GPT_6_2_Sol", "GitHub Copilot")], "var(--gpt)", "hosted, slowest"),
                  ("Qwen 4", q4["tps"], "var(--qwen)", "local"), ("Qwen 3.8", q38["tps"], "var(--qwen)", "local")]
    left, ht = hbars(speed_rows, fmt=lambda v: f"{v:.0f}", top=24)
    left += t(0, 10, "output tokens per second", "lbl")
    time_rows = [("Hosted", f["hosted_all"], "var(--text2)", "median solved day"), ("Qwen 4", q4["median_s"], "var(--qwen)", f"{q4['solved']:.0f} of {q4['possible']} parts"), ("Qwen 3.8", q38["median_s"], "var(--qwen)", f"{q38['solved']:.0f} of {q38['possible']} parts")]
    right, ht2 = hbars(time_rows, fmt=secs, top=24)
    right += t(0, 10, "median time of a solved day", "lbl")
    return svg(340, ht + 4, left, "Generation speed"), svg(340, ht + 4, right, "Median time of a solved day, local against hosted")


def kpis(f):
    c, e, tt = f["counts"], f["effort"], f["extra"]
    first = c["ok"] / f["possible"]
    hs, q38, q4 = f["hosted_secs"], f["local"]["Qwen3_8_27b"], f["local"]["Qwen4_35b_a3b"]
    small = small_share(f, [m for fam in ("Claude", "GPT") for m in R.LADDERS[fam][:1]])
    return [
        (f"{first:.1%}", "of parts right on the first try", f"{c['ok']:,} of {f['possible']:,}, and {f['spotless']} of {f['contestants']} contestants never missed"),
        (pct(e["Cost"][0]), "cost of high against low effort", f"{pct(e['Output tokens'][0])} output tokens, changed {f['needed']} of {f['cases']} cases"),
        (f"{tier_ratio(f, 'Claude'):.0f}x / {tier_ratio(f, 'GPT'):.0f}x", "largest vs smallest model", f"Claude / GPT at low effort, the smallest solved {small:.0%}"),
        (pct(tt[("Claude Code", "Total tokens")]), "total tokens of Claude Code vs FreeHand", f"Codex {pct(tt[('Codex', 'Total tokens')])}, Copilot CLI {pct(tt[('Copilot CLI', 'Total tokens')])}, same model and effort"),
        (f"{secs(hs['CC'])} : {secs(hs['GHCP'])}", "median hosted day, Claude Code vs Copilot CLI", f"Copilot CLI takes {pct(f['time_vs_fh']['mean'] - 1)} on average against FreeHand, same provider"),
        (f"{q4['tps']:.0f} : {q38['tps']:.0f}", "tokens/s, Qwen 4 vs Qwen 3.8", f"a solved day takes {secs(q4['median_s'])} against {secs(q38['median_s'])}"),
    ]


def texts(f):
    c, e = f["counts"], f["effort"]
    cheap, dear = f["perfect_hosted"][0], f["perfect_hosted"][-1]
    tt, q4, q38 = f["extra"], f["local"]["Qwen4_35b_a3b"], f["local"]["Qwen3_8_27b"]
    hard = ", ".join(map(str, f["hard"][:-1])) + f" and {f['hard'][-1]}"
    return [
        ("What worked", f"Cleanly scoped puzzles are solved. {c['ok'] / f['possible']:.1%} of {f['possible']:,} parts were right on the first try, and {f['flawless_models']} of {f['models']} models never missed one. "
                        f"The misses cluster on days {hard}. Puzzle difficulty, not model choice, decided most of the outcome."),
        ("What it cost", f"Effort and size are paid for in tokens. High effort costs {pct(e['Cost'][0])} and writes {pct(e['Output tokens'][0])} output tokens, and changed the outcome in {f['needed']} of {f['cases']} cases. "
                         f"The largest model costs {tier_ratio(f, 'Claude'):.0f}x (Claude) and {tier_ratio(f, 'GPT'):.0f}x (GPT) the smallest. "
                         f"Perfect scores ran from EUR {cheap[0]:.2f} to {dear[0]:.2f}, {dear[0] / cheap[0]:.0f}x apart."),
        ("What it means", f"A clean harness needs far fewer tokens ({pct(tt[('Claude Code', 'Total tokens')])} on Claude Code), but wall time follows the provider's generation speed, not the harness. "
                          f"Local Qwen 4 is {q4['tps'] / q38['tps']:.1f}x faster than Qwen 3.8, with the same output and no better answers. "
                          f"Advent of Code no longer separates these models, only cost and speed do."),
    ]


def font_face():
    def face(name, file, weight):
        data = base64.b64encode((OUT / "fonts" / file).read_bytes()).decode()
        return f"@font-face{{font-family:'{name}';font-weight:{weight};font-style:normal;src:url(data:font/woff2;base64,{data}) format('woff2')}}"
    return face("Geist", "geist-latin.woff2", "300 600") + face("Geist Mono", "geist-mono-latin.woff2", "400 500")


LAYOUT = """
.wrap { width: 210mm; height: 297mm; padding: 7mm 9mm 4mm; gap: 1.5mm; }
.kpis { grid-template-columns: repeat(3, 1fr); }
.kpi .big { font-size: 1.55rem; }
.charts { grid-template-columns: repeat(2, 1fr); }
.tile.wide { grid-column: span 2; }
.tile.wide .pair { grid-template-columns: 1fr 1fr; }
.texts { grid-template-columns: repeat(3, 1fr); }
.theme-toggle { display: none; }
header h1 { font-size: 1.6rem; }
.scene-head { font-size: 6.1px; display: block; margin-top: 0; }
.pill.n { display: none; }
.scene-foot { font-size: 5.4px; }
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
header .eyebrow { font-family: var(--mono); font-size: 0.78rem; color: var(--muted); margin-bottom: 0.3rem; letter-spacing: .02em; }
.pills { display: flex; flex-wrap: wrap; gap: 0.35rem; }
.pill { font-family: var(--mono); font-size: 0.72rem; padding: 0.15rem 0.6rem; border-radius: 99px; background: var(--blue-light); color: var(--blue-text); border: 1px solid var(--line); white-space: nowrap; }
.pill.g { background: var(--green-light); color: var(--green-text); }
.pill.n { background: var(--neutral); color: var(--text2); }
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
.chart { width: 100%; height: auto; display: block; margin-top: auto; }
.pair { display: grid; grid-template-columns: 1fr 1fr; gap: 0.8rem; margin-top: auto; }
.lbl { fill: var(--muted); font: 400 8.6px var(--mono); }
.lbl2 { fill: var(--muted); font: 400 7.6px var(--mono); }
.val { fill: var(--text); font: 600 10px var(--sans); }
.val2 { fill: var(--text2); font: 500 9.6px var(--sans); }
.val3 { fill: var(--text2); font: 500 8.4px var(--mono); }
.val3.red { fill: var(--red); font-weight: 600; }
.grid { stroke: var(--line); stroke-width: 1; }
.axis { stroke: var(--line2); stroke-width: 1; }
.whisk { stroke: var(--line2); stroke-width: 1.4; }
.texts { display: grid; grid-template-columns: repeat(3, 1fr); gap: inherit; }
.text { padding: 0.55rem 0.8rem; }
.text h4 { margin: 0 0 0.25rem; font-family: var(--mono); font-size: 0.74rem; font-weight: 500; color: var(--blue); text-transform: uppercase; letter-spacing: .06em; }
.text p { margin: 0; font-size: 0.8rem; color: var(--text2); line-height: 1.5; }
footer { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 0.3rem 1.5rem; font-family: var(--mono); font-size: 0.68rem; color: var(--muted); }
footer a { color: var(--blue); text-decoration: none; }
.theme-toggle { font: 500 0.72rem var(--mono); color: var(--text2); background: var(--surface); border: 1px solid var(--line2); cursor: pointer; }
@media (max-width: 1180px) { .kpis { grid-template-columns: repeat(3, 1fr); } .charts { grid-template-columns: repeat(2, 1fr); } .scene-head { display: none; } }
@media (max-width: 720px) { .kpis { grid-template-columns: repeat(2, 1fr); } .charts, .texts { grid-template-columns: 1fr; } .tile.wide { grid-column: auto; } .pair { grid-template-columns: 1fr; } }
@page { size: A4; margin: 0; }
html.a4 { font-size: 10px; }
html.a4 body { background: var(--bg); }
html.a4 { LAYOUT }
@media print { html { font-size: 10px; } body { background: var(--bg); } html { LAYOUT } }
"""

JS = """
(() => {
  const root = document.documentElement, flags = location.hash.slice(1).split(",");
  const saved = (() => { try { return localStorage.getItem("onepager-theme"); } catch (e) { return null; } })();
  const dark = flags.includes("dark") || (!flags.includes("light") && (saved ? saved === "dark" : matchMedia("(prefers-color-scheme: dark)").matches));
  if (dark) root.dataset.theme = "dark";
  if (flags.includes("a4")) root.classList.add("a4");
  addEventListener("load", () => { const w = document.querySelector(".wrap"); root.dataset.h = document.body.scrollHeight; root.dataset.over = w.scrollHeight - w.clientHeight; });
  document.querySelector(".theme-toggle").addEventListener("click", () => {
    const next = root.dataset.theme === "dark" ? "light" : "dark";
    if (next === "dark") root.dataset.theme = "dark"; else delete root.dataset.theme;
    try { localStorage.setItem("onepager-theme", next); } catch (e) {}
  });
})();
"""


def tile(num, title, sub, body, wide=False):
    return f'<section class="card tile{" wide" if wide else ""}"><h3><span>{num}</span>{esc(title)}</h3><p>{esc(sub)}</p>{body}</section>'


def build():
    f = facts()
    c, e = f["counts"], f["effort"]
    spot_ladder = f"{tier_ratio(f, 'Claude'):.0f}x and {tier_ratio(f, 'GPT'):.0f}x"
    local_l, local_r = chart_local(f)
    tiles = [
        tile("01", "Everything sits at the ceiling", "Hosted contestants, one dot each. Price does not buy correctness.", chart_saturation(f)),
        tile("02", "Effort is paid, rarely needed", f"Median extra per run, high vs low, whisker is the range over 11 models. Needed in {f['needed']} of {f['cases']} cases, a case is one part for one harness and model.", chart_effort(f)),
        tile("03", "Bigger models cost far more", f"Smallest to largest costs {spot_ladder}. High effort adds about 2x.", chart_tier(f)),
        tile("04", "Only 4 of 12 days bite", "Median output tokens per day, red days are where runs retried or failed.", chart_days(f)),
        tile("05", "Harnesses add bloat", "Extra tokens a vendor harness needs on top of FreeHand.", chart_bloat(f)),
        tile("06", "Provider sets the pace", "Copilot CLI and FreeHand share a provider, and a pace.", chart_time(f)),
        tile("07", "Local models get there, slowly", "Qwen 3.8 and 4 on a MacBook M5 Pro, 64 GB. Same output tokens, 2.6x the speed.", f'<div class="pair">{local_l}{local_r}</div>', wide=True),
    ]
    cards = "".join(f'<div class="card kpi"><div class="big">{esc(big)}</div><div class="lab">{esc(lab)}</div><div class="sub">{esc(sub)}</div></div>' for big, lab, sub in kpis(f))
    blocks = "".join(f'<div class="card text"><h4>{esc(h)}</h4><p>{esc(p)}</p></div>' for h, p in texts(f))
    pills = [("12 days", ""), (f"{f['contestants']} contestants", ""), (f"{f['runs']} runs", ""), ("4 harnesses", "g"), (f"{f['models']} models", "g"), ("low and high effort", "g"), ("3 attempts per part", "n"), ("Python", "n")]
    pill_html = "".join(f'<span class="pill {k}">{esc(v)}</span>' for v, k in pills)
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Things I learned from letting AI agents solve Advent of Code 2026</title>
<style>{font_face()}{CSS.replace('LAYOUT', LAYOUT)}</style>
</head>
<body>
<div class="wrap">
<pre class="ascii stars" aria-hidden="true">{A.starfield().html()}</pre>
<header>
<div class="head-text"><div><div class="eyebrow">advent of code 2026 / benchmark</div><h1>Things I learned from letting AI agents solve Advent of Code 2026</h1></div>
<div class="pills">{pill_html}<button class="theme-toggle pill" type="button">light / dark</button></div></div>
<pre class="ascii scene-head" aria-hidden="true">{A.scene_head().html()}</pre>
</header>
<div class="kpis">{cards}</div>
<div class="charts">{''.join(tiles)}</div>
<div class="texts">{blocks}</div>
<div class="scene-foot" aria-hidden="true"><pre class="ascii">{A.scene_foot().html()}</pre></div>
<footer><span>Source: runs.csv, attempts.csv, speed.csv. Costs are list prices, local models are free.</span><span>Full report: <a href="https://github.com/RamsesKools/aoc-2026/blob/main/results/REPORT.md">github.com/RamsesKools/aoc-2026</a></span></footer>
</div>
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


def export(page):
    browser, url = chrome(), page.as_uri()
    for theme in ("light", "dark"):
        shoot(browser, f"{url}#{theme}", OUT / f"screen-{theme}.png", SCREEN)
        shoot(browser, f"{url}#{theme},a4", OUT / f"a4-{theme}.png", A4)
        subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-sandbox", "--no-pdf-header-footer", f"--print-to-pdf={OUT / f'a4-{theme}.pdf'}", f"{url}#{theme}"], check=True, capture_output=True)


def main():
    page = build()
    print(f"wrote {page}")
    if "--export" in sys.argv:
        export(page)
        print(f"exported PNG and PDF to {OUT}")


if __name__ == "__main__":
    main()
