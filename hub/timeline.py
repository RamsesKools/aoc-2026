"""Condensed timeline of a worker transcript (Claude Code, Copilot, Codex or FreeHand).

Usage: python -m hub.timeline TRANSCRIPT [--width N]
"""

import json
import sys
from datetime import datetime
from pathlib import Path

GAP = 300


def ts(value) -> float:
    if isinstance(value, (int, float)) or str(value).replace(".", "").isdigit():
        return float(value)
    return datetime.fromisoformat(str(value).replace("Z", "+00:00")).timestamp()


def flat(text, width: int) -> str:
    text = " ".join(str(text).split())
    return text if len(text) <= width else text[:width] + f"... [{len(text)} chars]"


def text_of(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return " ".join(c.get("text", "") if isinstance(c, dict) else str(c) for c in content)
    return str(content or "")


def claude(path: Path):
    for line in path.read_text().splitlines():
        rec = json.loads(line)
        t = rec.get("timestamp")
        if rec.get("type") == "system" and rec.get("subtype") not in ("stop_hook_summary", "turn_duration"):
            yield t, "SYSTEM", f"{rec.get('subtype')}: {rec.get('content', '')}"
        if rec.get("isCompactSummary"):
            yield t, "COMPACT", text_of(rec.get("message", {}).get("content"))
            continue
        if rec.get("type") not in ("assistant", "user"):
            continue
        content = rec["message"].get("content")
        if isinstance(content, str):
            yield t, "USER" if rec["type"] == "user" else "SAY", content
            continue
        for b in content or []:
            kind = b.get("type")
            if kind == "text":
                yield t, "USER" if rec["type"] == "user" else "SAY", b["text"]
            elif kind == "thinking":
                yield t, "THINK", b.get("thinking", "")
            elif kind == "tool_use":
                args = b["input"]
                yield t, "CALL", f"{b['name']}: {args.get('command') or args.get('file_path') or json.dumps(args)}"
            elif kind == "tool_result":
                yield t, "ERR" if b.get("is_error") else "OUT", text_of(b.get("content"))


def copilot(path: Path):
    for line in path.read_text().splitlines():
        rec = json.loads(line)
        t, kind, data = rec.get("timestamp"), rec["type"], rec.get("data", {})
        if kind == "user.message":
            yield t, "USER", data.get("content", "")
        elif kind == "assistant.message":
            if data.get("reasoningText"):
                yield t, "THINK", data["reasoningText"]
            if data.get("content"):
                yield t, "SAY", data["content"]
        elif kind == "tool.execution_start" and data["toolName"] not in ("read_bash", "list_bash"):
            args = data.get("arguments") or {}
            yield t, "CALL", f"{data['toolName']}: {args.get('command') or args.get('path') or json.dumps(args)}"
        elif kind == "tool.execution_complete":
            res = text_of((data.get("result") or {}).get("content", ""))
            yield t, "OUT" if data.get("success") else "ERR", res or json.dumps(data.get("error"))
        elif "compaction" in kind or kind.startswith("session.error") or kind == "session.warning":
            yield t, "SYSTEM", f"{kind} {json.dumps(data)}"


def codex(path: Path):
    for line in path.read_text().splitlines():
        rec = json.loads(line)
        t, p = rec.get("timestamp"), rec.get("payload", {})
        kind = p.get("type")
        if rec["type"] == "compacted" or kind in ("context_compacted", "error", "stream_error"):
            yield t, "SYSTEM", f"{rec['type']} {kind} {p.get('message', '')}"
        if rec["type"] != "response_item":
            continue
        if kind == "message":
            role = "USER" if p.get("role") == "user" else "SAY"
            yield t, role, " ".join(c.get("text", "") for c in p.get("content", []))
        elif kind == "reasoning":
            yield t, "THINK", " ".join(s.get("text", "") for s in p.get("summary", []))
        elif kind in ("function_call", "custom_tool_call"):
            raw = p.get("arguments") or p.get("input", "")
            try:
                args = json.loads(raw)
                raw = args.get("cmd") or raw
            except (ValueError, AttributeError):
                pass
            yield t, "CALL", f"{p.get('name')}: {raw}"
        elif kind in ("function_call_output", "custom_tool_call_output"):
            yield t, "OUT", text_of(p.get("output", ""))


def freehand(path: Path):
    for line in path.read_text().splitlines():
        rec = json.loads(line)
        t, kind = rec["ts"], rec["kind"]
        if kind == "user":
            yield t, "USER", rec.get("text", "")
        elif kind == "assistant":
            yield t, "SAY", rec.get("text", "")
        elif kind == "reasoning":
            yield t, "THINK", rec.get("text", "")
        elif kind == "tool_call":
            yield t, "CALL", json.loads(rec["args"]).get("command", rec["args"])
        elif kind == "tool_result":
            out = Path(rec["output"]).read_text(errors="replace") if rec.get("output") else ""
            out = out.split("\n", 1)[1] if out.startswith("$ ") and "\n" in out else out
            meta = f"exit {rec.get('exit_code')} {rec.get('duration_s')}s{' KILLED' if rec.get('killed') == 'True' else ''}"
            yield t, "OUT" if str(rec.get("exit_code")) == "0" else "ERR", f"[{meta}] {out}"
        elif kind == "model_call" and rec.get("status") != "completed":
            yield t, "SYSTEM", f"model_call {rec.get('status')} latency {rec.get('latency_s')}s"
        elif kind not in ("model_call",):
            yield t, "SYSTEM", f"{kind} {flat(rec, 300)}"


WIDTH = {"USER": 400, "SAY": 400, "THINK": 250, "CALL": 250, "OUT": 160, "ERR": 300, "COMPACT": 200, "SYSTEM": 300}


def main() -> None:
    path = Path(sys.argv[1])
    scale = float(sys.argv[sys.argv.index("--width") + 1]) / 100 if "--width" in sys.argv else 1.0
    parse = {"events.jsonl": copilot, "journal.jsonl": freehand}.get(path.name)
    parse = parse or (codex if path.name.startswith("rollout-") else claude)
    start = prev = None
    for t, kind, text in parse(path):
        if t is None or not str(text).strip():
            continue
        now = ts(t)
        start = start if start is not None else now
        if prev is not None and now - prev > GAP:
            print(f"          ---- gap {int(now - prev)}s ----")
        prev = now
        m, s = divmod(int(now - start), 60)
        print(f"{m // 60:02}:{m % 60:02}:{s:02} {kind:6} {flat(text, int(WIDTH[kind] * scale))}")


if __name__ == "__main__":
    main()
