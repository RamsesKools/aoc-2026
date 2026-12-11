"""Advent of Code 2026 day 11: Sprawling Warehouse."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LINE = re.compile(r"acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?")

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
    """Return (sign, constant, comparison, bound) per instruction."""
    program = []
    for line in text.strip().splitlines():
        match = LINE.fullmatch(line.strip())
        if not match:
            raise ValueError(f"cannot parse: {line!r}")
        add, sub, op, bound = match.groups()
        sign, const = (1, int(add)) if add is not None else (-1, int(sub))
        program.append((sign, const, op, int(bound) if op else 0))
    return program


def run(program, acc):
    for sign, const, op, bound in program:
        if op is None or (acc < bound if op == "<" else acc > bound):
            acc = sign * acc + const
    return acc


def merge(intervals):
    """Merge overlapping or adjacent inclusive integer intervals."""
    merged = []
    for lo, hi in sorted(intervals):
        if merged and lo <= merged[-1][1] + 1:
            merged[-1][1] = max(merged[-1][1], hi)
        else:
            merged.append([lo, hi])
    return merged


def preimage(program, target):
    """Return all starting values ending at target, as disjoint intervals."""
    inf = float("inf")
    current = [[target, target]]
    for sign, const, op, bound in reversed(program):
        if op is None:
            run_lo, run_hi, skip_lo, skip_hi = -inf, inf, inf, -inf
        elif op == "<":
            run_lo, run_hi, skip_lo, skip_hi = -inf, bound - 1, bound, inf
        else:
            run_lo, run_hi, skip_lo, skip_hi = bound + 1, inf, -inf, bound
        previous = []
        for lo, hi in current:
            # Values that ran the instruction, then values that skipped it.
            a, b = (lo - const, hi - const) if sign == 1 else (const - hi, const - lo)
            previous.append((max(a, run_lo), min(b, run_hi)))
            previous.append((max(lo, skip_lo), min(hi, skip_hi)))
        current = merge((lo, hi) for lo, hi in previous if lo <= hi)
    return current


def count(intervals):
    return sum(hi - lo + 1 for lo, hi in intervals)


if __name__ == "__main__":
    assert run(parse(EXAMPLE), 2026) == 3545
    found = preimage(parse(EXAMPLE), 2026)
    brute = [x for x in range(-10000, 10000) if run(parse(EXAMPLE), x) == 2026]
    assert [x for lo, hi in found for x in range(lo, hi + 1)] == brute
    assert count(found) == 40
    program = parse((ROOT / "inputs/day11/puzzle_input.txt").read_text())
    print("Part 1:", run(program, 2026))
    locations = preimage(program, 2026)
    assert all(run(program, x) == 2026 for pair in locations for x in pair)
    print("Part 2:", count(locations), f"({len(locations)} intervals)")
