"""Hub-only answer checker backed by the gitignored answers/dayNN.json.

Check:  uv run python -m scripts.check_answer check DAY PART ANSWER
Record: uv run python -m scripts.check_answer record DAY PART ANSWER correct|wrong [HINT]
Exit code 0 means correct, 1 wrong, 2 unknown (submit online, then record the result).
"""

import argparse
import json
import sys
from pathlib import Path

ANSWERS = Path(__file__).resolve().parents[1] / "answers"


def load(day: int) -> dict:
    path = ANSWERS / f"day{day:02d}.json"
    return json.loads(path.read_text()) if path.exists() else {}


def check(day: int, part: int, answer: str) -> int:
    known = load(day).get(str(part), {})
    if "correct" in known:
        ok = known["correct"] == answer
        print("CORRECT" if ok else "WRONG")
        return 0 if ok else 1
    if answer in known.get("wrong", {}):
        print(f"WRONG {known['wrong'][answer]}".strip())
        return 1
    print("UNKNOWN: submit online, then record the result")
    return 2


def record(day: int, part: int, answer: str, outcome: str, hint: str) -> None:
    data = load(day)
    entry = data.setdefault(str(part), {})
    if outcome == "correct":
        entry["correct"] = answer
    else:
        entry.setdefault("wrong", {})[answer] = hint
    ANSWERS.mkdir(exist_ok=True)
    (ANSWERS / f"day{day:02d}.json").write_text(json.dumps(data, indent=2) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name in ("check", "record"):
        p = sub.add_parser(name)
        p.add_argument("day", type=int)
        p.add_argument("part", type=int, choices=(1, 2))
        p.add_argument("answer")
        if name == "record":
            p.add_argument("outcome", choices=("correct", "wrong"))
            p.add_argument("hint", nargs="?", default="")
    args = parser.parse_args()
    if args.cmd == "check":
        sys.exit(check(args.day, args.part, args.answer))
    record(args.day, args.part, args.answer, args.outcome, args.hint)


if __name__ == "__main__":
    main()
