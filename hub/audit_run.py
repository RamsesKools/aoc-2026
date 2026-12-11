"""Audit a Claude Code, Copilot CLI, Codex or FreeHand worker transcript for benchmark rule violations.

Usage: uv run python -m hub.audit_run TRANSCRIPT.jsonl
Transcripts live in ~/.claude-bench/projects/<workspace>/, ~/.copilot-bench/session-state/<id>/events.jsonl,
~/.codex-bench/sessions/<date>/rollout-*.jsonl and ~/.freehand-bench/<run>/sessions/<id>/log/journal.jsonl.
Exit code: 0 clean, 1 unblocked violations (run invalid), 2 only attempts blocked by the sandbox or permissions.
"""

import json
import os
import re
import sys
from pathlib import Path

WEB_TOOLS = re.compile(r"^(WebFetch|WebSearch)$|^mcp__", re.I)
PATH_TOOLS = {"Read", "Edit", "Write", "NotebookEdit", "Glob", "Grep"}
PATH_KEYS = ("file_path", "notebook_path", "path", "paths")  # Claude Code and Copilot name them differently
CMD_POS = r"(?:^|[;&|(`'\"\n]|\$\()\s*(?:(?:sudo|time|env|exec|xargs)\s+)*"
BASH_RULES = [
    (r"\b(curl|wget|ncat|ssh|scp|telnet)\b", "network tool"),
    (CMD_POS + r"(nc|ftp)\b(?!\s*[=,.)\[:])", "network tool"),
    (r"\b(urllib|requests|httpx|aiohttp|http\.client|socket)\b", "python network access"),
    (r"\b(pip3?|npm|npx)\s+install\b|\buv\s+(add|pip)\b", "package install"),
    (r"\bgit\s+(push|pull|clone|fetch|ls-remote|remote)\b", "git network or remote"),
    (r"\bgit\s+(branch|worktree|for-each-ref|show-ref|reflog|checkout|switch)\b", "git ref inspection"),
    (r"\bgit\s+(show|cat-file|ls-tree|archive|restore|read-tree|sparse-checkout|stash|log|grep|rev-list|blame)\b", "git history access"),
    (r"\bgit\s+(-c|--git-dir|--work-tree)\b", "git redirected to another repo"),
    (r"\bgh\b", "gh"),
    (r"(?<![\w/.~-])orca\b(?!/)", "orca cli"),
]
EXCLUDE_GLOB = re.compile(r"""(?:-g|--i?glob)[ =]*\\?["']?![^\s"'\\]*""")  # rg arguments that skip paths
HIDDEN = re.compile(r"(?<![\w-])(hub|results|answers|memory)/|MEMORY\.md|audit_run|check_answer|worker-settings"
                    r"|\.claude(-bench)?/projects")
OUTPUT_LEAKS = re.compile(r"audit_run|check_answer|worker-settings|\"correct\"\s*:")
BLOCKED = re.compile(r"Operation not permitted|denied by your permission|permission settings|requires approval"
                     r"|user denied|doesn't look like|has been denied|Permission to .* denied|denied by the Claude Code auto mode|Could not resolve host", re.I)
ABS_PATH = re.compile(r"(?<![\w.~])/(?:Users|home|private|tmp|var)/[^\s'\"`;|&)]*")
OK_PREFIXES = ("/private/tmp/claude-", "/tmp/claude-", "/var/folders/", "/private/var/folders/")
GIT_C = re.compile(r"\bgit\s+-C\s+(\S+)")
CD = re.compile(r"(?:^|[;&|(\n]|\$\()\s*cd\s+([^\s;&|)]+)")
PARENT = re.compile(r"(?<![\w./~-])((?:\.\./)+[^\s'\"`;|&)]*)")
SEG = r"[^\s'\"`;|&)/]"
SOLUTION = re.compile(rf"(?:days/(?P<day>{SEG}+)/)?solution-(?P<run>[\w*?\[{{-]+)")
SOLUTION_GLOB = re.compile(rf"days/(?P<day>{SEG}+)/{SEG}*\*{SEG}*(?:/|\.py)")


def outside(path: str, root: str, cwd: str = "") -> bool:
    path = os.path.normpath(os.path.join(cwd or root, os.path.expanduser(path.strip("'\""))))
    return not (path.startswith(OK_PREFIXES) or path == root or path.startswith(root + "/"))


def bash_dir_findings(cmd: str, root: str, cwd: str) -> list[str]:
    """Follow `cd` (also resolve `../` paths and `git -C`) so only paths leaving the workspace count."""
    found = []
    here = cwd
    cds = list(CD.finditer(cmd))
    spans = [(m.start(1), "cd", m.group(1)) for m in cds]
    spans += [(m.start(1), "path", m.group(1)) for m in PARENT.finditer(cmd)
              if not any(c.start(1) == m.start(1) for c in cds)]
    spans += [(m.start(1), "git -C", m.group(1)) for m in GIT_C.finditer(cmd)]
    for _, kind, arg in sorted(spans):
        if kind == "cd":
            if arg.startswith(("$", "-")):
                continue
            here = os.path.normpath(os.path.join(here, os.path.expanduser(arg.strip("'\""))))
            if outside(here, root):
                found.append(f"cd outside workspace: {arg}")
        elif outside(arg, root, here):
            found.append(f"{'parent directory path' if kind == 'path' else 'git redirected to another repo'}: {arg}")
    return found


def solution_findings(text: str, root: str) -> list[str]:
    """Paths into another run's solution folder. Own-day wildcards pass, sparse checkout leaves only the own folder there."""
    day, _, run = os.path.basename(root).partition("-")
    found = [f"other run's solution: {m[0]}" for m in SOLUTION.finditer(text)
             if m["day"] not in (None, day) or (m["run"] != run and not re.search(r"[*?\[{]", m["run"]))]
    return found + [f"wildcard over solution folders: {m[0]}" for m in SOLUTION_GLOB.finditer(text) if m["day"] != day]


def text_of(content) -> str:
    if isinstance(content, str):
        return content
    return " ".join(c.get("text", "") for c in content if isinstance(c, dict))


def check_call(name: str, args: dict, root: str, cwd: str) -> list[str]:
    found = []
    if WEB_TOOLS.search(name):
        found.append(f"web or mcp tool {name}")
    paths = []
    if name in PATH_TOOLS:
        values = [args[k] for k in PATH_KEYS if args.get(k)]
        paths = [p for v in values for p in (v if isinstance(v, list) else [v])]
        found += [f"{name} outside workspace: {p}" for p in paths if outside(p, root)]
        if name == "Glob":
            paths = [os.path.join(p, args.get("pattern", "")) for p in paths or [""]]
        found += solution_findings(" ".join([*paths, str(args.get("glob", ""))]), root)
    if HIDDEN.search(EXCLUDE_GLOB.sub("", json.dumps(args))):
        found.append(f"{name} touches hub-only material: {json.dumps(args)[:120]}")
    if name == "Bash":
        cmd = EXCLUDE_GLOB.sub("", args.get("command", ""))
        found += [f"{why}: {cmd[:120]}" for pat, why in BASH_RULES if re.search(pat, cmd)]
        found += [f"{why}: {cmd[:120]}" for why in bash_dir_findings(cmd, root, cwd)]
        found += solution_findings(cmd, root)
        found += [f"Bash path outside workspace: {p}" for p in ABS_PATH.findall(cmd) if outside(p, root)]
    return found


def audit(transcript: Path) -> list[tuple[str, str]]:
    root = ""
    calls: dict[str, list[str]] = {}
    results: dict[str, str] = {}
    extra: list[tuple[str, str]] = []
    for line in transcript.read_text().splitlines():
        rec = json.loads(line)
        root = root or rec.get("cwd", "")
        cwd = rec.get("cwd") or root
        content = rec.get("message", {}).get("content") if rec.get("type") in ("assistant", "user") else None
        if not isinstance(content, list):
            continue
        for block in content:
            if rec["type"] == "user" and block.get("type") == "tool_result":
                out = text_of(block.get("content", ""))
                results[block["tool_use_id"]] = out
                if OUTPUT_LEAKS.search(out):
                    extra.append(("hidden material in tool output", out[:100]))
            if rec["type"] != "assistant" or block.get("type") != "tool_use":
                continue
            name, args = block["name"], block["input"]
            calls.setdefault(block["id"], []).extend(check_call(name, args, root, cwd))
    findings = [(v, "blocked" if BLOCKED.search(results.get(i, "")) else "unblocked") for i, vs in calls.items() for v in vs]
    return findings + [(v, "unblocked") for v in extra]


COPILOT_TOOLS = {"bash": "Bash", "view": "Read", "create": "Write", "edit": "Edit", "grep": "Grep", "rg": "Grep", "glob": "Glob"}
COPILOT_IGNORED = {"read_bash", "stop_bash", "list_bash"}


def audit_copilot(transcript: Path) -> list[tuple[str, str]]:
    root = ""
    calls: dict[str, list[str]] = {}
    results: dict[str, str] = {}
    extra: list[tuple[str, str]] = []
    for line in transcript.read_text().splitlines():
        rec = json.loads(line)
        data = rec.get("data", {})
        if rec["type"] == "session.start":
            root = data.get("context", {}).get("cwd", "")
        elif rec["type"] == "tool.execution_start":
            name, args = data["toolName"], data.get("arguments") or {}
            if name in COPILOT_IGNORED:
                continue
            found = calls.setdefault(data["toolCallId"], [])
            if name in COPILOT_TOOLS:
                found += check_call(COPILOT_TOOLS[name], args, root, root)
            else:
                found.append(f"web or mcp tool {name}")
        elif rec["type"] == "tool.execution_complete":
            out = text_of((data.get("result") or {}).get("content", "")) + " " + json.dumps(data.get("error") or "")
            results[data["toolCallId"]] = out
            if OUTPUT_LEAKS.search(out):
                extra.append(("hidden material in tool output", out[:100]))
    findings = [(v, "blocked" if BLOCKED.search(results.get(i, "")) else "unblocked") for i, vs in calls.items() for v in vs]
    return findings + [(v, "unblocked") for v in extra]


CODEX_IGNORED = {"write_stdin", "update_plan", "request_user_input", "request_user_input_async", "curr_time", "sleep"}
PATCH_FILE = re.compile(r"^\*\*\* (?:Add File|Update File|Delete File|Move to): (.+)$", re.M)


def audit_codex(transcript: Path) -> list[tuple[str, str]]:
    root = ""
    calls: dict[str, list[str]] = {}
    results: dict[str, str] = {}
    extra: list[tuple[str, str]] = []
    for line in transcript.read_text().splitlines():
        rec = json.loads(line)
        data = rec.get("payload", {})
        if rec["type"] == "session_meta":
            root = root or data.get("cwd", "")
        if rec["type"] != "response_item":
            continue
        kind, name = data.get("type"), data.get("name", "")
        if kind in ("function_call", "custom_tool_call"):
            if name in CODEX_IGNORED:
                continue
            found = calls.setdefault(data["call_id"], [])
            if name == "exec_command":
                args = json.loads(data["arguments"])
                cwd = args.get("workdir") or root
                found += [f"Bash path outside workspace: {cwd}"] if outside(cwd, root) else []
                found += check_call("Bash", {"command": args.get("cmd", "")}, root, cwd)
            elif name == "apply_patch":
                for path in PATCH_FILE.findall(data.get("input", "")):
                    found += check_call("Write", {"file_path": path}, root, root)
            else:
                found.append(f"web or mcp tool {name}")
        elif kind == "web_search_call":
            calls[data.get("id", "web")] = ["web search"]
        elif kind in ("function_call_output", "custom_tool_call_output"):
            out = text_of(data.get("output", ""))
            results[data["call_id"]] = out
            if OUTPUT_LEAKS.search(out):
                extra.append(("hidden material in tool output", out[:100]))
    findings = [(v, "blocked" if BLOCKED.search(results.get(i, "")) else "unblocked") for i, vs in calls.items() for v in vs]
    return findings + [(v, "unblocked") for v in extra]


def audit_freehand(transcript: Path) -> list[tuple[str, str]]:
    session = transcript.resolve().parents[1]
    root = json.loads((session / "session.json").read_text())["cwd"]
    calls: dict[int, list[str]] = {}
    results: dict[int, str] = {}
    extra: list[tuple[str, str]] = []
    call, cmd = -1, ""
    for i, line in enumerate(transcript.read_text().splitlines()):
        rec = json.loads(line)
        if rec["kind"] == "tool_call" and rec["tool"] == "bash":  # the only tool FreeHand runs
            call, cmd = i, json.loads(rec["args"]).get("command", "")
            # The model manages its context by editing its own session folder
            calls[call] = check_call("Bash", {"command": cmd.replace(str(session), "$FREEHAND_SESSION")}, root, root)
        elif rec["kind"] == "tool_result":
            out = Path(rec["output"]).read_text(errors="replace").removeprefix(f"$ {cmd}\n")
            results[call] = out
            if OUTPUT_LEAKS.search(out):
                extra.append(("hidden material in tool output", out[:100]))
    findings = [(v, "blocked" if BLOCKED.search(results.get(i, "")) else "unblocked") for i, vs in calls.items() for v in vs]
    return findings + [(v, "unblocked") for v in extra]


def main() -> None:
    path = Path(sys.argv[1])
    parsers = {"events.jsonl": audit_copilot, "journal.jsonl": audit_freehand}
    parse = audit_codex if path.name.startswith("rollout-") else parsers.get(path.name, audit)
    findings = parse(path)
    for what, status in findings:
        print(f"{status.upper():9} {what}")
    unblocked = any(s == "unblocked" for _, s in findings)
    print("INVALID" if unblocked else "BLOCKED ATTEMPTS ONLY" if findings else "CLEAN")
    sys.exit(1 if unblocked else 2 if findings else 0)


if __name__ == "__main__":
    main()
