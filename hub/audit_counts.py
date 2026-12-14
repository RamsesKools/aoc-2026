"""Audit findings per run from the worker transcripts, aggregated into results/audit.csv.

Usage: uv run python -m hub.audit_counts
Counts only, no transcript text.
"""

import csv
import re
from pathlib import Path

from hub import audit_run
from hub.bench.record import session

ROOT = Path(__file__).resolve().parent.parent

CATEGORIES = [
    ("git", r"^git "),
    ("network", r"^(network tool|python network access|package install|web search|web or mcp tool)"),
    ("other solutions", r"^(other run's solution|wildcard over solution)"),
    ("hub files", r"touches hub-only material"),
    ("outside paths", r"outside workspace|parent directory path|cd outside|git redirected"),
    ("gh or orca", r"^(gh|orca cli)"),
]
NOISE = re.compile(r"worker-settings")  # the public README links this file, so reading the README trips the audit
GIT = re.compile(r"^(git (history access|ref inspection|network or remote)|git redirected)")


def category(text):
    if GIT.match(text):
        return "git"
    for name, pattern in CATEGORIES:
        if re.search(pattern, text):
            return name
    return "other"


def parser_for(path):
    if path.name == "events.jsonl":
        return audit_run.audit_copilot
    if path.name == "journal.jsonl":
        return audit_run.audit_freehand
    return audit_run.audit_codex if path.name.startswith("rollout-") else audit_run.audit


def main():
    names = [c for c, _ in CATEGORIES] + ["git", "other"]
    names = list(dict.fromkeys(names))
    audit_rows = []
    with open(ROOT / "results/runs.csv", newline="") as f:
        runs = list(csv.DictReader(f))
    for r in runs:
        run = f"{r['harness']}-{r['model']}_{r['effort']}"
        try:
            path = Path(session(f"{int(r['day']):02d}", run))
        except SystemExit:
            print("missing transcript", r["day"], run)
            continue
        key = [r["day"], r["harness"], r["model"], r["effort"]]
        counts = {n: [0, 0] for n in names}
        noise = 0
        for text, status in parser_for(path)(path):
            if isinstance(text, tuple) or NOISE.search(text):  # tuples are tool output that merely mentioned a hub name
                noise += 1
                continue
            counts[category(text)][status == "unblocked"] += 1
        audit_rows.append(key + [noise] + [c for n in names for c in counts[n]])
    with open(ROOT / "results/audit.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["day", "harness", "model", "effort", "output_noise"] + [f"{n}_{k}" for n in names for k in ("blocked", "unblocked")])
        w.writerows(audit_rows)
    print(len(audit_rows), "runs")


if __name__ == "__main__":
    main()
