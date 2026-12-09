import re
import sys
from pathlib import Path

AT_RE = re.compile(r"^(\w+) is at (-?\d+),(-?\d+)$")
OFFSET_RE = re.compile(r"^(\w+) is ([+-]?\d+),([+-]?\d+) from (\w+)$")
BETWEEN_RE = re.compile(r"^(\w+) is between (\w+) and (\w+)$")
PART = 1
TARGET = {1: "SHOVEL", 2: "X"}


def parse(text: str) -> dict:
    rules = {}
    for raw in text.strip().splitlines():
        line = raw.strip()
        if not line:
            continue
        if m := AT_RE.match(line):
            rules[m[1]] = ("at", int(m[2]), int(m[3]))
        elif m := OFFSET_RE.match(line):
            rules[m[1]] = ("off", int(m[2]), int(m[3]), m[4])
        elif m := BETWEEN_RE.match(line):
            rules[m[1]] = ("between", m[2], m[3])
        else:
            raise ValueError(f"Unparsed line: {line!r}")
    return rules


def solve_location(rules: dict, target: str) -> tuple[int, int]:
    known: dict[str, tuple[int, int]] = {}
    pending = dict(rules)
    progress = True
    while progress and target not in known:
        progress = False
        for name in list(pending):
            rule = pending[name]
            kind = rule[0]
            if kind == "at":
                known[name] = (rule[1], rule[2])
            elif kind == "off":
                ref = rule[3]
                if ref in known:
                    x, y = known[ref]
                    known[name] = (x + rule[1], y + rule[2])
                else:
                    continue
            elif kind == "between":
                a, b = rule[1], rule[2]
                if a in known and b in known:
                    ax, ay = known[a]
                    bx, by = known[b]
                    known[name] = ((ax + bx) // 2, (ay + by) // 2)
                else:
                    continue
            del pending[name]
            progress = True
    if target not in known:
        raise ValueError(f"{target} could not be resolved")
    return known[target]


def main() -> None:
    part = int(sys.argv[1]) if len(sys.argv) > 1 else PART
    path = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    if path is None:
        path = Path(__file__).resolve().parents[3] / "inputs" / "day07" / "puzzle_input.txt"
    rules = parse(path.read_text())
    x, y = solve_location(rules, TARGET[part])
    print(f"{x},{y}")


if __name__ == "__main__":
    main()
