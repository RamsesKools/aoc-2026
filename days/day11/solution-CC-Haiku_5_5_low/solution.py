"""Day 11: Sprawling Warehouse - part 1.

Runs the logistics software on a single accumulator, starting at 2026.
"""

import re
import sys
from pathlib import Path

INPUT = Path(__file__).resolve().parents[3] / "inputs" / "day11" / "puzzle_input.txt"

LINE_RE = re.compile(
    r"^acc = (?:acc \+ (?P<add>-?\d+)|(?P<sub>-?\d+) - acc)"
    r"(?: if acc (?P<op><|>) (?P<cond>-?\d+))?$"
)


def parse(text: str):
    program = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        m = LINE_RE.match(line)
        if m is None:
            raise ValueError(f"Cannot parse instruction: {line!r}")
        program.append(m)
    return program


def run(program, start: int) -> int:
    acc = start
    for m in program:
        if m.group("op") is not None:
            cond = int(m.group("cond"))
            if m.group("op") == "<" and not acc < cond:
                continue
            if m.group("op") == ">" and not acc > cond:
                continue
        if m.group("add") is not None:
            acc = acc + int(m.group("add"))
        else:
            acc = int(m.group("sub")) - acc
    return acc


def solve(text: str, start: int = 2026) -> int:
    return run(parse(text), start)


def main() -> None:
    text = INPUT.read_text()
    print(solve(text))


if __name__ == "__main__":
    sys.exit(main())
