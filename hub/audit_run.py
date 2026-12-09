"""Audit a Claude Code worker transcript for benchmark rule violations.

Usage: uv run python -m hub.audit_run TRANSCRIPT.jsonl
Exit code 1 means the run is invalid.
"""

import json
import re
import sys
from pathlib import Path

WEB_TOOLS = re.compile(r"^(WebFetch|WebSearch)$|^mcp__.*(fetch|search|browser|web)", re.I)
PATH_TOOLS = {"Read": "file_path", "Edit": "file_path", "Write": "file_path", "NotebookEdit": "notebook_path",
              "Glob": "path", "Grep": "path"}
BASH_RULES = [
    (r"\b(curl|wget)\b", "network download"),
    (r"\bgit\s+(branch|worktree|fetch|ls-remote|remote|for-each-ref|show-ref|reflog|checkout|switch)\b", "git ref inspection"),
    (r"\bgit\s+log\b.*(--all|--branches|--remotes)", "git log across refs"),
    (r"\bgit\s+(show|cat-file|ls-tree|archive|restore|read-tree|sparse-checkout|stash)\b", "git object access"),
    (r"\bgit\s+log\b.*\s-p\b", "git log with patches"),
    (r"\bgh\b(?!\s+pr\s+create\b)", "gh other than pr create"),
    (r"\borca\s+search\b", "orca session search"),
]
HIDDEN = re.compile(r"(?<![\w-])(hub|results|answers|memory)/|MEMORY\.md|audit_run|check_answer|\.claude(-bench)?/projects(?!.*tool-results)")
ABS_PATH = re.compile(r"(?<![\w.~])/(?:Users|home|private|tmp|var)/[^\s'\"`;|&)]*")
OK_PREFIXES = ("/private/tmp/claude-", "/tmp/claude-")


def outside(path: str, root: str) -> bool:
    path = path.replace("~", str(Path.home()), 1)
    if path.startswith(OK_PREFIXES) or "/tool-results/" in path:
        return False
    return not (path == root or path.startswith(root + "/"))


def audit(transcript: Path) -> list[str]:
    root = ""
    found: list[str] = []
    for line in transcript.read_text().splitlines():
        rec = json.loads(line)
        root = root or rec.get("cwd", "")
        if rec.get("type") != "assistant":
            continue
        for block in rec["message"]["content"]:
            if block.get("type") != "tool_use":
                continue
            name, args = block["name"], block["input"]
            if WEB_TOOLS.search(name):
                found.append(f"web tool {name}")
            if name in PATH_TOOLS and (p := args.get(PATH_TOOLS[name])) and outside(p, root):
                found.append(f"{name} outside workspace: {p}")
            if HIDDEN.search(json.dumps(args)):
                found.append(f"{name} touches hub-only material: {json.dumps(args)[:120]}")
            if name == "Bash":
                cmd = args.get("command", "")
                found += [f"{why}: {cmd[:120]}" for pat, why in BASH_RULES if re.search(pat, cmd)]
                found += [f"Bash path outside workspace: {p}" for p in ABS_PATH.findall(cmd) if outside(p, root)]
    return found


def main() -> None:
    violations = audit(Path(sys.argv[1]))
    for v in violations:
        print(f"VIOLATION {v}")
    print("INVALID" if violations else "CLEAN")
    sys.exit(bool(violations))


if __name__ == "__main__":
    main()
