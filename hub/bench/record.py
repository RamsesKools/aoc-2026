"""usage: record.py DAY RUN P1 [P2] [--valid yes|no]

P1, P2: one letter per submitted attempt, c = correct, w = wrong (e.g. wc: attempt 1 wrong, attempt 2 correct).
P2 = x: Part 2 was unlocked but the worker gave up without submitting (0 attempts, no attempts.csv row).
P2 = -: the day has no Part 2 puzzle (empty part2 columns).
Hub prompts are labelled from their text: the starter and wrong-answer replies start attempts, "continue" replies extend the current one, anything else is a commit.
Audits the session of the run, then appends rows to results/runs.csv and results/attempts.csv.
"""
import csv
import glob
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

HUB = Path(__file__).resolve().parents[2]
WS = Path.home() / "orca/workspaces/aoc-2026"
SESSIONS = Path.home() / ".copilot-bench/session-state"
CC_PROJECTS = Path.home() / ".claude-bench/projects"
CODEX_SESSIONS = Path.home() / ".codex-bench/sessions"
FREEHAND_RUNS = Path.home() / ".freehand-bench"


def sh(*cmd):
    return subprocess.run(["uv", "run", "python", "-m", *cmd], cwd=HUB, capture_output=True, text=True)


def session(day, run):
    if run.startswith("FH-"):
        hits = list(FREEHAND_RUNS.glob(f"day{day}-{run}-*/sessions/*/log/journal.jsonl"))
        if not hits:
            sys.exit(f"no session for {run}")
        return max(hits, key=lambda p: p.stat().st_mtime)
    if run.startswith("CDX-"):
        cwd = f"{WS}/day{day}-{run}"
        hits = [p for p in CODEX_SESSIONS.glob("*/*/*/rollout-*.jsonl") if json.loads(p.open().readline())["payload"].get("cwd") == cwd]
        if not hits:
            sys.exit(f"no session for {run}")
        return max(hits, key=lambda p: p.stat().st_mtime)
    if run.startswith("CC-"):
        d = CC_PROJECTS / f"-Users-ramses-kools-orca-workspaces-aoc-2026-day{day}-{run}".replace("_", "-")
        hits = list(d.glob("*.jsonl"))
        if not hits:
            sys.exit(f"no session for {run}")
        return max(hits, key=lambda p: p.stat().st_mtime)
    cwd = f"cwd: {WS}/day{day}-{run}"
    hits = [p for p in glob.glob(f"{SESSIONS}/*/workspace.yaml") if cwd in Path(p).read_text().splitlines()]
    if not hits:
        sys.exit(f"no session for {run}")
    return Path(max(hits, key=lambda p: Path(p).stat().st_mtime)).parent / "events.jsonl"


def prompt_texts(ev):
    """Text of every hub prompt, parallel to hub.timing's segments."""
    out, pending = [], False
    for line in ev.read_text().splitlines():
        rec = json.loads(line)
        if kind := rec.get("kind"):
            if kind == "user" and not rec.get("context_only"):
                out.append(rec.get("text", ""))
            continue
        payload = rec.get("payload", {})
        event = payload.get("type") if rec.get("type") == "event_msg" else None
        if event == "task_started":
            out.append("")
            pending = True
        elif pending and event == "item_completed" and payload.get("item", {}).get("type") == "UserMessage":
            out[-1] = " ".join(c.get("text", "") for c in payload["item"]["content"])
            pending = False
        elif rec.get("type") == "user.message":
            out.append(rec["data"]["content"])
        elif rec.get("type") == "user" and isinstance(rec["message"]["content"], str) and not rec["message"]["content"].startswith("<task-notification>"):
            out.append(rec["message"]["content"])
    return out


def label_prompts(texts, attempts1, has_part2):
    labels, attempt, cur = [], 0, "commit"
    for t in texts:
        if "You are a benchmark run" in t:
            attempt, cur = 1, "p1a1" if attempts1 else "commit"
        elif "That answer is wrong" in t:
            if attempt < attempts1:
                attempt += 1
                cur = f"p1a{attempt}"
            else:
                cur = "commit"
        elif "part2.md is now in days" in t and has_part2:
            cur = "p2a1"
        elif "Part One was correct" in t or "Yes, that is the complete" in t:
            cur = "commit"
        labels.append(cur)
    return labels


def main():
    args = sys.argv[1:]
    valid = None
    if "--valid" in args:
        i = args.index("--valid")
        valid = args[i + 1]
        del args[i : i + 2]
    day, run, p1 = args[0], args[1], args[2]
    p2 = args[3] if len(args) > 3 else ""
    gave_up = p2 == "x"
    no_part2 = p2 == "-"
    if gave_up or no_part2:
        p2 = ""
    n = str(int(day))
    harness, rest = run.split("-", 1)
    model, effort = rest.rsplit("_", 1)
    ev = session(day, run)

    a = sh("hub.audit_run", str(ev))
    if valid is None:
        if a.returncode != 0:
            sys.exit(f"audit exit {a.returncode}, decide with --valid yes|no:\n{a.stdout[-1500:]}")
        valid = "yes"

    if no_part2:
        labels = label_prompts(prompt_texts(ev), len(p1), False)
        want = {f"p1a{i + 1}" for i in range(len(p1))}
    else:
        labels = [f"p1a{i + 1}" for i in range(len(p1))] + [f"p2a{i + 1}" for i in range(len(p2))] + (["p2x"] if gave_up else [])
        want = set(labels)
    t = sh("hub.timing", str(ev), *labels).stdout.strip().splitlines()
    if t and t[0].startswith("label"):
        t = t[1:]
    secs = {}
    for row in t:
        label, _, sec = row.split(",")
        secs[label] = round(secs.get(label, 0) + float(sec), 1)
    if no_part2:
        secs.pop("commit", None)
    if set(secs) != want:
        sys.exit(f"timing labels do not match the transcript: {labels} {secs}")
    if harness in ("CC", "CDX"):
        sid = ev.stem[-36:] if harness == "CDX" else ev.stem
        flags = ["--codex"] if harness == "CDX" else []
        rows = csv.reader(sh("hub.cost", *flags, datetime.now().strftime("%Y-%m-%d")).stdout.strip().splitlines())
        c = next((r for r in rows if r[0] == sid), None)
        if c is None:
            sys.exit(f"no codeburn cost row for session {sid}")
        _, _, calls, inp, out, reas, cw, cr, eur = c
        cost = ""
    else:
        module = "hub.freehand_cost" if harness == "FH" else "hub.copilot_cost"
        c = list(csv.reader(sh(module, str(ev)).stdout.strip().splitlines()))[1]
        _, _, calls, inp, out, reas, cw, cr, cost = c
        eur = ""

    def ok(s):
        return "yes" if s.endswith("c") else "no"

    with open(HUB / "results/runs.csv", "a", newline="") as f:
        csv.writer(f, lineterminator="\n").writerow(
            [n, harness, model, effort, len(p1), ok(p1), "" if no_part2 else len(p2), "" if no_part2 else ok(p2) if p2 else "no", valid, calls, inp, out, reas, cw, cr, eur, cost]
        )
    with open(HUB / "results/attempts.csv", "a", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        for part, s in (("1", p1), ("2", p2)):
            for i, ch in enumerate(s):
                w.writerow([n, harness, model, effort, part, i + 1, "correct" if ch == "c" else "wrong", secs[f"p{part}a{i + 1}"]])
    print(f"{run}: valid={valid} calls={calls} cost={cost or eur} secs={secs}")


if __name__ == "__main__":
    main()
