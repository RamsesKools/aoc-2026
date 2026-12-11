"""Wall-clock time per attempt from a Claude Code, Copilot CLI, Codex or FreeHand worker transcript.

Usage: uv run python -m hub.timing TRANSCRIPT.jsonl LABEL...
Each prompt the hub sent (the starter prompt, an unlock, wrong-answer feedback, commit instructions) starts a segment
that ends with the worker's last message before the next prompt, so the hub's own waiting time is excluded.
LABEL names the segments in order, e.g. p1a1 p2a1 commit. Prints CSV: label, start, seconds.
"""

import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


def ts(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def segments(transcript: Path) -> list[tuple[str, str]]:
    starts: list[str] = []
    ends: list[str] = []
    for line in transcript.read_text().splitlines():
        rec = json.loads(line)
        if kind := rec.get("kind"):  # FreeHand
            at = datetime.fromtimestamp(rec["ts"], timezone.utc).isoformat()
            if kind == "user" and not rec.get("context_only"):
                starts.append(at)
                ends.append(at)
            elif kind in ("model_call", "assistant", "tool_result") and starts:
                ends[-1] = at
            continue
        event = rec["payload"].get("type") if rec.get("type") == "event_msg" else None  # Codex
        if rec.get("type") == "user.message" or event == "task_started":
            starts.append(rec["timestamp"])
            ends.append(rec["timestamp"])
        elif (rec.get("type") in ("assistant.message", "tool.execution_complete", "response_item") or event == "task_complete") and starts:
            ends[-1] = rec["timestamp"]
        elif rec.get("type") == "user" and isinstance(rec["message"]["content"], str) and not rec["message"]["content"].startswith("<task-notification>"):
            starts.append(rec["timestamp"])
            ends.append(rec["timestamp"])
        elif rec.get("type") in ("assistant", "user") and starts:
            ends[-1] = rec["timestamp"]
    return list(zip(starts, ends))


def main() -> None:
    segs, labels = segments(Path(sys.argv[1])), sys.argv[2:]
    if len(segs) != len(labels):
        sys.exit(f"{len(segs)} segments but {len(labels)} labels")
    writer = csv.writer(sys.stdout)
    writer.writerow(["label", "start", "seconds"])
    for label, (start, end) in zip(labels, segs):
        writer.writerow([label, start, round((ts(end) - ts(start)).total_seconds(), 1)])


if __name__ == "__main__":
    main()
