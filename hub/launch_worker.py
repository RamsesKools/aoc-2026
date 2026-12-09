"""Launch a sandboxed benchmark worker in an existing worktree.

Usage: uv run python -m hub.launch_worker WORKTREE DAY MODEL EFFORT PROMPT [extra claude args]
"""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HUB = Path(__file__).resolve().parents[1]
HOME = Path.home()
CONFIG_DIR = HOME / ".claude-bench"
HIDDEN = [HUB / d for d in ("hub", "answers", "results", "inputs", "days", "scripts")] + [HOME / ".claude", CONFIG_DIR / "projects"]
SPARSE = ["/*", "!/hub/", "!/results/", "!/days/*/solution-*/"]
GIT_DENY = ["branch", "worktree", "fetch", "ls-remote", "remote", "for-each-ref", "show-ref", "reflog", "checkout", "switch",
            "show", "cat-file", "ls-tree", "archive", "restore", "read-tree", "sparse-checkout", "log", "grep", "rev-list",
            "-C", "--git-dir", "-c", "--work-tree"]
GH_DENY = ["api", "pr list", "pr view", "pr diff", "search", "repo"]
TOOLS = "Bash,Read,Edit,Write,Glob,Grep"


def settings() -> dict:
    deny = [f"Read(/{p}/**)" for p in HIDDEN]
    deny += [f"Read(**/{n}/**)" for n in ("hub", "results", "answers", "memory")] + ["Read(**/MEMORY.md)", "Edit(**/memory/**)"]
    deny += [f"Bash(git {g}:*)" for g in GIT_DENY] + [f"Bash(gh {g}:*)" for g in GH_DENY]
    deny += ["Bash(curl:*)", "Bash(wget:*)", "Bash(orca search:*)"]
    return {
        "autoMemoryEnabled": False,
        "claudeMdExcludes": [str(HOME / ".claude" / "CLAUDE.md")],
        "sandbox": {
            "enabled": True,
            "failIfUnavailable": True,
            "allowUnsandboxedCommands": False,
            "autoAllowBashIfSandboxed": True,
            "filesystem": {"denyRead": [str(p) for p in HIDDEN], "allowWrite": [str(HOME / ".cache" / "uv")]},
            "network": {"allowedDomains": ["github.com", "api.github.com"]},
        },
        "permissions": {"deny": deny},
    }


def main() -> None:
    worktree, day, model, effort, prompt, *rest = sys.argv[1:]
    worktree = Path(worktree).resolve()
    subprocess.run(["git", "sparse-checkout", "set", "--no-cone", *SPARSE], cwd=worktree, check=True)
    src = HUB / "inputs" / f"day{int(day):02d}" / "puzzle_input.txt"
    dst = worktree / "inputs" / src.parent.name / src.name
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(src, dst)
    settings_file = CONFIG_DIR / f"worker-settings-{worktree.name}.json"
    settings_file.write_text(json.dumps(settings(), indent=1))
    os.chdir(worktree)
    os.environ.update(CLAUDE_CONFIG_DIR=str(CONFIG_DIR), CLAUDE_CODE_DISABLE_AUTO_MEMORY="1")
    cmd = ["claude", "--model", model, "--effort", effort, "--permission-mode", "acceptEdits", "--tools", TOOLS,
           "--disable-slash-commands", "--strict-mcp-config", "--settings", str(settings_file), *rest, "--", prompt]
    os.execvp("claude", cmd)


if __name__ == "__main__":
    main()
