import csv
import html
from pathlib import Path

import report as R

RESULTS = Path(__file__).resolve().parents[1]
W = 760


def esc(s):
    return html.escape(str(s))


def text(x, y, s, cls="ft", anchor="start"):
    return f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{anchor}">{esc(s)}</text>'


def svg(h, body, label):
    defs = '<defs><marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" class="arrowhead"/></marker></defs>'
    return f'<svg viewBox="0 0 {W} {h}" role="img" aria-label="{esc(label)}" class="figsvg">{defs}{body}</svg>'


def arrow(x1, y1, x2, y2):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="arrow" marker-end="url(#ah)"/>'


def roles():
    b = ['<rect x="4" y="20" width="290" height="190" rx="10" class="box hub"/>', text(22, 48, "Hub agent", "fh")]
    for i, line in enumerate(["prepares the puzzle files", "starts the contestant agents", "checks every answer", "audits and records", "never solves a puzzle"]):
        b.append(text(22, 80 + i * 22, line, "fs"))
    for k, d in enumerate((16, 8, 0)):
        b.append(f'<rect x="{500 + d}" y="{50 - d}" width="244" height="160" rx="10" class="box worker{" back" if d else ""}"/>')
    b += [text(520, 94, "Contestant agent", "fh"), text(520, 124, "one harness", "fs"), text(520, 146, "one model, one effort level", "fs"), text(520, 168, "one day, a fresh session", "fs"),
          text(622, 232, "x 576, each in its own workspace", "fs", "middle")]
    for y, label, direction in ((70, "prompt, part1.md, input", 1), (112, "the answer", -1), (154, "correct or wrong + hint", 1), (190, "unlocks part2.md", 1)):
        b.append(arrow(300, y, 490, y) if direction > 0 else arrow(490, y, 300, y))
        b.append(text(395, y - 8, label, "fs", "middle"))
    return svg(244, "".join(b), "The hub agent sends prompts and checks answers, each of the 576 contestant agents only talks to the hub agent")


def flow():
    steps = [("1", "Set up", ["worktree + branch", "hub files hidden"]), ("2", "Launch", ["Orca terminal", "same prompt"]),
             ("3", "Check", ["answer comes in,", "verdict goes out"]), ("4", "Unlock", ["part2.md arrives", "if part 1 is right"]),
             ("5", "Finish", ["commit, audit,", "record, PR, merge"])]
    w, gap = 140, 15
    b = []
    for i, (n, name, lines) in enumerate(steps):
        x = i * (w + gap)
        b.append(f'<rect x="{x}" y="10" width="{w}" height="56" rx="10" class="box step"/>')
        b.append(text(x + 14, 44, n, "fn") + text(x + 40, 44, name, "fh"))
        for j, line in enumerate(lines):
            b.append(text(x + w / 2, 92 + j * 17, line, "fs", "middle"))
        if i < len(steps) - 1:
            b.append(arrow(x + w + 1, 38, x + w + gap - 1, 38))
    return svg(130, "".join(b), "The five steps of a run: set up, launch, check, unlock, finish")


def layers():
    names = [("OS sandbox", "no network, no reads or writes outside the workspace"),
             ("Permissions", "git, gh, web search, MCP and subagents denied"),
             ("Clean config", "no memory, skills, hooks or my global instructions"),
             ("Hidden files", "hub/, results/, answers/, other runs, part2.md")]
    b = []
    for i, (name, sub) in enumerate(names):
        x, y = i * 36, i * 28
        b.append(f'<rect x="{x}" y="{y}" width="{W - 2 * x}" height="{330 - 2 * y}" rx="12" class="box layer l{i}"/>')
        b.append(text(x + 16, y + 22, name, "fh") + text(x + 16 + 8.4 * len(name) + 14, y + 22, sub, "fs"))
    x, y = 4 * 36, 4 * 28
    b.append(f'<rect x="{x}" y="{y}" width="{W - 2 * x}" height="{330 - 2 * y}" rx="10" class="box worker"/>')
    b.append(text(W / 2, y + 36, "Contestant agent", "fh", "middle") + text(W / 2, y + 58, "sees part1.md, part2.md once unlocked, the input and AGENTS.md", "fs", "middle"))
    return svg(334, "".join(b), "A contestant agent sits inside four layers of restrictions")


def audit_stats():
    rows = list(csv.DictReader(open(RESULTS / "audit.csv")))
    cats = [k[: -len("_blocked")] for k in rows[0] if k.endswith("_blocked")]
    through = [r for r in rows if any(int(r[c + "_unblocked"]) for c in cats)]
    blocked = [r for r in rows if any(int(r[c + "_blocked"]) for c in cats)]
    only = [r for r in blocked if r not in through]
    per = {c: (sum(int(r[c + "_blocked"]) > 0 for r in rows), sum(int(r[c + "_unblocked"]) > 0 for r in rows)) for c in cats}
    flagged = len({id(r) for r in blocked} | {id(r) for r in through})
    return {"runs": len(rows), "blocked": len(blocked), "through": len(through), "only": len(only), "clean": len(rows) - flagged, "per": per}


def audit(s):
    total, x0 = s["runs"], 0
    parts = [("clean", s["clean"], "seg clean"), ("blocked only", s["only"], "seg blocked"), ("got through", s["through"], "seg through")]
    b = [text(0, 14, f"Outcome of the audit, all {total} runs", "fs")]
    for name, n, cls in parts:
        w = W * n / total
        b.append(f'<rect x="{x0:.1f}" y="26" width="{w:.1f}" height="34" class="{cls}"><title>{name}: {n} runs</title></rect>')
        b.append(text(x0 + 10, 48, n, "fseg"))
        x0 += w
    for k, (name, n, cls) in enumerate(parts):
        lx = k * 200
        b.append(f'<rect x="{lx}" y="76" width="10" height="10" rx="2" class="{cls}"/>' + text(lx + 16, 85, name, "fs"))
    b.append(text(0, 128, "Runs per kind of finding", "fs"))
    rows = sorted(((c, *v) for c, v in s["per"].items() if any(v)), key=lambda r: -(r[1] + r[2]))
    scale = (W - 200) / max(max(r[1], r[2]) for r in rows)
    for i, (c, bl, th) in enumerate(rows):
        y = 146 + i * 36
        b.append(text(0, y + 18, c, "ft"))
        b.append(f'<rect x="150" y="{y}" width="{max(bl * scale, 1):.1f}" height="11" rx="2" class="seg blocked"><title>{c}: {bl} runs blocked</title></rect>')
        b.append(f'<rect x="150" y="{y + 14}" width="{max(th * scale, 1):.1f}" height="11" rx="2" class="seg through"><title>{c}: {th} runs got through</title></rect>')
        b.append(text(150 + bl * scale + 8, y + 10, bl, "fv") + text(150 + th * scale + 8, y + 24, th, "fv"))
    ly = 146 + len(rows) * 36 + 8
    b.append(f'<rect x="150" y="{ly}" width="10" height="10" rx="2" class="seg blocked"/>' + text(166, ly + 9, "stopped by the sandbox or permissions", "fs"))
    b.append(f'<rect x="460" y="{ly}" width="10" height="10" rx="2" class="seg through"/>' + text(476, ly + 9, "ran, then judged by me", "fs"))
    return svg(ly + 22, "".join(b), "Audit outcome per run and findings per category")


def failure_days():
    groups = R.contestants()
    per_day = {d: {"Failed": 0, "Retry": 0} for d in range(1, R.DAYS + 1)}
    for runs in groups.values():
        for d in per_day:
            status = R.cell(d, runs.get(d))[0]
            if status in per_day[d]:
                per_day[d][status] += 1
    top = max(sum(c.values()) for c in per_day.values())
    ymax = top // 2 * 2 + 2
    x0, x1, y0, base = 40, W - 6, 44, 250
    slot = (x1 - x0) / len(per_day)
    bw = slot * 0.6
    scale = (base - y0) / ymax
    b = [text(0, 14, f"Runs per day with a failure or a retry, of all {len(groups)} contestants", "fs"),
         '<rect x="0" y="26" width="10" height="10" rx="2" class="bar failed"/>' + text(16, 35, "Failed", "fs"),
         '<rect x="90" y="26" width="10" height="10" rx="2" class="bar retry"/>' + text(106, 35, "Retry", "fs")]
    for v in range(0, ymax + 1, 2):
        y = base - v * scale
        b.append(f'<line x1="{x0}" y1="{y:.1f}" x2="{x1}" y2="{y:.1f}" class="gl"/>' + text(x0 - 8, y + 4, v, "fs", "end"))
    for i, (d, c) in enumerate(per_day.items()):
        x, f, r = x0 + i * slot + (slot - bw) / 2, c["Failed"], c["Retry"]
        if f:
            b.append(f'<rect x="{x:.1f}" y="{base - f * scale:.1f}" width="{bw:.1f}" height="{f * scale:.1f}" class="bar failed"><title>Day {d}: {f} failed</title></rect>')
        if r:
            b.append(f'<rect x="{x:.1f}" y="{base - (f + r) * scale:.1f}" width="{bw:.1f}" height="{r * scale:.1f}" class="bar retry"><title>Day {d}: {r} retry</title></rect>')
        if f + r:
            b.append(text(x + bw / 2, base - (f + r) * scale - 7, f + r, "fv", "middle"))
        b.append(text(x + bw / 2, base + 20, d, "fs", "middle"))
    b.append(text((x0 + x1) / 2, base + 42, "Day", "ft", "middle"))
    return svg(base + 50, "".join(b), "Runs per day that failed or needed a retry")


CAPTIONS = {"roles": "The hub agent talks to every contestant agent, the contestant agents never talk to each other.",
            "flow": "A run in five steps, a wrong answer sends the contestant agent back to step 3 up to three times.",
            "layers": "A contestant agent works inside four layers of restrictions.",
            "audit": "Most runs were clean. A run can show up in both kinds of finding.",
            "days": "Runs that failed or needed a retry, per day. Days without a bar were solved first try by every run."}


def render(content):
    stats = audit_stats()
    for key in ("runs", "blocked", "through", "only", "clean"):
        content = content.replace(f"@@{key}@@", str(stats[key]))
    figs = {"roles": roles(), "flow": flow(), "layers": layers(), "audit": audit(stats), "days": failure_days()}
    for name, fig in figs.items():
        content = content.replace(f"<p>@@fig:{name}@@</p>", f'<figure class="fig">{fig}<figcaption>{esc(CAPTIONS[name])}</figcaption></figure>')
    return content
