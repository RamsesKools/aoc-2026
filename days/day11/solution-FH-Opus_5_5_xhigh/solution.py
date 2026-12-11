"""Advent of Code 2026 day 11: Sprawling Warehouse."""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
INPUT = ROOT / "inputs" / "day11" / "puzzle_input.txt"

LINE_RE = re.compile(
    r"^acc = (?:acc \+ (?P<add>-?\d+)|(?P<sub>-?\d+) - acc)"
    r"(?: if acc (?P<op>[<>]) (?P<y>-?\d+))?$"
)

EXAMPLE = """\
acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359
"""


def parse(text):
    prog = []
    for line in text.strip().splitlines():
        m = LINE_RE.match(line.strip())
        if not m:
            raise ValueError(f"bad line: {line!r}")
        if m["add"] is not None:
            kind, x = "add", int(m["add"])
        else:
            kind, x = "sub", int(m["sub"])
        cond = (m["op"], int(m["y"])) if m["op"] else None
        prog.append((kind, x, cond))
    return prog


def run(prog, acc):
    for kind, x, cond in prog:
        if cond is not None:
            op, y = cond
            if op == "<" and not acc < y:
                continue
            if op == ">" and not acc > y:
                continue
        acc = acc + x if kind == "add" else x - acc
    return acc


def part1(text):
    return run(parse(text), 2026)


def merge(intervals):
    """Sort and merge overlapping/adjacent inclusive integer intervals."""
    out = []
    for lo, hi in sorted(i for i in intervals if i[0] <= i[1]):
        if out and lo <= out[-1][1] + 1:
            if hi > out[-1][1]:
                out[-1] = (out[-1][0], hi)
        else:
            out.append((lo, hi))
    return out


def intersect(intervals, lo, hi):
    """Clip intervals to [lo, hi]; None means unbounded."""
    out = []
    for a, b in intervals:
        if lo is not None:
            a = max(a, lo)
        if hi is not None:
            b = min(b, hi)
        if a <= b:
            out.append((a, b))
    return out


def preimage(instr, intervals):
    """All acc values that this instruction maps into the given interval set."""
    kind, x, cond = instr
    # Region (in acc before the instruction) where the instruction fires.
    if cond is None:
        true_region = [(None, None)]
    elif cond[0] == "<":
        true_region = [(None, cond[1] - 1)]
    else:
        true_region = [(cond[1] + 1, None)]
    # Complement: where the instruction is skipped (identity).
    if cond is None:
        false_region = []
    elif cond[0] == "<":
        false_region = [(cond[1], None)]
    else:
        false_region = [(None, cond[1])]

    if kind == "add":
        inv = [(lo - x, hi - x) for lo, hi in intervals]
    else:
        inv = [(x - hi, x - lo) for lo, hi in intervals]

    result = []
    for lo, hi in true_region:
        result += intersect(inv, lo, hi)
    for lo, hi in false_region:
        result += intersect(intervals, lo, hi)
    return merge(result)


def solve_inputs(prog, target):
    intervals = [(target, target)]
    for instr in reversed(prog):
        intervals = preimage(instr, intervals)
    return intervals


def part2(text):
    intervals = solve_inputs(parse(text), 2026)
    return sum(hi - lo + 1 for lo, hi in intervals)


def main():
    assert part1(EXAMPLE) == 3545, part1(EXAMPLE)
    assert part2(EXAMPLE) == 40, part2(EXAMPLE)
    text = Path(sys.argv[1]).read_text() if len(sys.argv) > 1 else INPUT.read_text()
    print("Part 1:", part1(text))
    print("Part 2:", part2(text))


if __name__ == "__main__":
    main()
