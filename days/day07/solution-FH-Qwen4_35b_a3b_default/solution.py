"""Advent of Code 2026 day 7: Lava Flows."""

import re
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]

AT_RE = re.compile(r"^(\w+) is at (-?\d+),(-?\d+)$")
FROM_RE = re.compile(r"^(\w+) is ([+-]\d+),([+-]\d+) from (\w+)$")
BETWEEN_RE = re.compile(r"^(\w+) is between (\w+) and (\w+)$")


def parse(text):
    """Return (absolute, offsets, mids) mapping instruction kinds."""
    absolute, offsets, mids = {}, {}, {}
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        if m := AT_RE.match(line):
            absolute[m[1]] = (int(m[2]), int(m[3]))
        elif m := FROM_RE.match(line):
            offsets[m[1]] = ((int(m[2]), int(m[3])), m[4])
        elif m := BETWEEN_RE.match(line):
            mids[m[1]] = (m[2], m[3])
        else:
            raise ValueError(f"line {lineno}: unrecognised instruction: {line!r}")
    return absolute, offsets, mids


def resolve(absolute, offsets, mids, target="SHOVEL"):
    """Work out the coordinates of `target`, or None while unknown."""
    known = {name: (Fraction(x), Fraction(y)) for name, (x, y) in absolute.items()}

    def half(names):
        acc = None
        for name in names:
            point = known.get(name)
            if point is None:
                return None
            acc = point if acc is None else (acc[0] + point[0], acc[1] + point[1])
        n = len(names)
        return (acc[0] / n, acc[1] / n)

    for _ in range(len(known) + len(offsets) + len(mids) + 1):
        progress = False
        for name, ((dx, dy), src) in list(offsets.items()):
            if name in known or src not in known:
                continue
            known[name] = (known[src][0] + dx, known[src][1] + dy)
            progress = True
        for name, (a, b) in list(mids.items()):
            if name in known:
                continue
            point = half((a, b))
            if point is None:
                continue
            known[name] = point
            progress = True
        if target in known:
            return known[target]
        if not progress:
            return None
    return None


def main():
    example = """\
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""
    args = [a for a in sys.argv[1:] if a != "--test"]
    if "--test" in sys.argv:
        point = resolve(*parse(example))
        print("example SHOVEL:", point)
        assert point == (10185, 13797), point
        return

    path = Path(args[0]) if args else ROOT / "inputs/day07/puzzle_input.txt"
    text = path.read_text()
    point = resolve(*parse(text))
    if point is None:
        print("SHOVEL could not be resolved", file=sys.stderr)
        raise SystemExit(1)
    x, y = (int(p) if p.denominator == 1 else p for p in point)
    print(f"SHOVEL is at {x},{y}")


if __name__ == "__main__":
    main()
