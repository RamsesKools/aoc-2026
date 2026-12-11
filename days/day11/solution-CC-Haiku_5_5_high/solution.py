"""Day 11: Sprawling Warehouse - part 1.

Interprets the logistics software: a single accumulator `acc` with two
instruction forms, each optionally guarded by `if acc < Y` or `if acc > Y`:

    acc = acc + X
    acc = X - acc
"""

import re
import sys
from pathlib import Path

INSTRUCTION = re.compile(
    r"^acc = (?:acc \+ (?P<add>-?\d+)|(?P<sub>-?\d+) - acc)"
    r"(?: if acc (?P<op><|>) (?P<y>-?\d+))?$"
)


def parse(text: str) -> list[tuple]:
    program = []
    for lineno, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line:
            continue
        match = INSTRUCTION.match(line)
        if match is None:
            raise ValueError(f"line {lineno}: cannot parse {line!r}")
        if match["add"] is not None:
            kind, x = "add", int(match["add"])
        else:
            kind, x = "sub", int(match["sub"])
        cond = None
        if match["op"] is not None:
            cond = (match["op"], int(match["y"]))
        program.append((kind, x, cond))
    return program


def run(program: list[tuple], start: int) -> int:
    acc = start
    for kind, x, cond in program:
        if cond is not None:
            op, y = cond
            if op == "<" and not acc < y:
                continue
            if op == ">" and not acc > y:
                continue
        acc = acc + x if kind == "add" else x - acc
    return acc


def solve(text: str, item: int = 2026) -> int:
    return run(parse(text), item)


# Intervals are inclusive (lo, hi) pairs; the sentinels stand in for infinity.
NEG_INF = -(10**40)
POS_INF = 10**40


def normalize(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Sort and merge overlapping or adjacent inclusive intervals."""
    merged: list[tuple[int, int]] = []
    for lo, hi in sorted(i for i in intervals if i[0] <= i[1]):
        if merged and lo <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], hi))
        else:
            merged.append((lo, hi))
    return merged


def intersect(a: list[tuple[int, int]], b: list[tuple[int, int]]) -> list[tuple[int, int]]:
    out = []
    for alo, ahi in a:
        for blo, bhi in b:
            lo, hi = max(alo, blo), min(ahi, bhi)
            if lo <= hi:
                out.append((lo, hi))
    return normalize(out)


def invert_step(
    targets: list[tuple[int, int]], kind: str, x: int, cond: tuple | None
) -> list[tuple[int, int]]:
    """Return the accumulator values that, after one instruction, land in `targets`.

    The forward map is f(a) = a + x (add) or f(a) = x - a (sub). Its inverse is
    a = b - x (add) or a = x - b (sub). Conditions only restrict which inputs
    apply the map; inputs failing the condition pass through unchanged.
    """
    if kind == "add":
        mapped = [(lo - x, hi - x) for lo, hi in targets]
    else:
        mapped = [(x - hi, x - lo) for lo, hi in targets]

    if cond is None:
        return normalize(mapped)

    op, y = cond
    region = [(NEG_INF, y - 1)] if op == "<" else [(y + 1, POS_INF)]
    complement = [(y, POS_INF)] if op == "<" else [(NEG_INF, y)]
    # Inputs satisfying the condition are mapped; the rest keep their value.
    return normalize(intersect(mapped, region) + intersect(targets, complement))


def count_inputs(program: list[tuple], target: int) -> int:
    """Count starting accumulator values that end at `target`, working backwards."""
    valid = [(target, target)]
    for kind, x, cond in reversed(program):
        valid = invert_step(valid, kind, x, cond)
    return sum(hi - lo + 1 for lo, hi in valid)


def solve_part2(text: str, target: int = 2026) -> int:
    return count_inputs(parse(text), target)


def main() -> None:
    # Workspace root is four levels above this file: days/dayNN/<folder>/solution.py
    root = Path(__file__).resolve().parents[3]
    path = root / "inputs" / "day11" / "puzzle_input.txt"
    if len(sys.argv) > 1:
        path = Path(sys.argv[1])
    text = path.read_text()
    print(f"Part 1: {solve(text)}")
    print(f"Part 2: {solve_part2(text)}")


if __name__ == "__main__":
    main()
