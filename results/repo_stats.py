"""Count the merged PRs, commits and lines of agent code, and write results/repostats.json for the one-pager.

Needs the gh CLI logged in with access to the repo.
Usage: uv run results/repo_stats.py
"""

import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CODE = (".py", ".cpp", ".js", ".go")


def run(*cmd):
    return subprocess.run(cmd, cwd=ROOT, check=True, capture_output=True, text=True).stdout


def main():
    prs = int(run("gh", "pr", "list", "--state", "merged", "--limit", "5000", "--json", "number", "-q", "length"))
    commits = int(run("git", "rev-list", "--count", "--no-merges", "origin/main"))
    files = run("git", "ls-tree", "-r", "--name-only", "origin/main", "days/").split("\n")
    loc = 0
    for f in files:
        if "/solution-" in f and f.endswith(CODE):
            loc += sum(1 for line in run("git", "show", f"origin/main:{f}").splitlines() if line.strip())
    stats = {"prs_merged": prs, "commits": commits, "loc": loc}
    (HERE / "repostats.json").write_text(json.dumps(stats, indent=2) + "\n")
    print(stats)


if __name__ == "__main__":
    main()
