import re
from math import inf
from pathlib import Path

LINE = re.compile(r"acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?")

EXAMPLE = """acc = acc + 48 if acc < 460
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
acc = acc + -359"""


def run(program: str, acc: int) -> int:
    for line in program.strip().splitlines():
        match = LINE.fullmatch(line.strip())
        assert match, line
        add, sub, op, limit = match.groups()
        if op == "<" and not acc < int(limit):
            continue
        if op == ">" and not acc > int(limit):
            continue
        acc = acc + int(add) if add is not None else int(sub) - acc
    return acc


def preimage(program: str, target: int) -> list[tuple[float, float]]:
    """All starting values ending at target, as sorted disjoint inclusive intervals."""
    found = [(target, target)]
    for line in reversed(program.strip().splitlines()):
        add, sub, op, limit = LINE.fullmatch(line.strip()).groups()
        # Where the instruction runs, and where it is skipped.
        run_lo, run_hi, skip = -inf, inf, None
        if op == "<":
            run_hi, skip = int(limit) - 1, (int(limit), inf)
        elif op == ">":
            run_lo, skip = int(limit) + 1, (-inf, int(limit))
        pieces = []
        for lo, hi in found:
            if add is not None:
                a, b = lo - int(add), hi - int(add)
            else:
                a, b = int(sub) - hi, int(sub) - lo
            pieces.append((max(a, run_lo), min(b, run_hi)))
            if skip:
                pieces.append((max(lo, skip[0]), min(hi, skip[1])))
        found = []
        for lo, hi in sorted(p for p in pieces if p[0] <= p[1]):
            if found and lo <= found[-1][1] + 1:
                found[-1] = (found[-1][0], max(found[-1][1], hi))
            else:
                found.append((lo, hi))
    return found


def count(intervals: list[tuple[float, float]]) -> int:
    assert all(isinstance(v, int) for pair in intervals for v in pair)
    return sum(hi - lo + 1 for lo, hi in intervals)


EXAMPLE_IDS = [
    412, 415, 416, 421, 422, 423, 424, 429, 430, 433, 438, 441, 442, 447,
    448, 449, 450, 455, 456, 459, 460, 463, 464, 469, 470, 471, 472, 477,
    478, 481, 486, 489, 490, 495, 496, 497, 498, 503, 504, 507,
]

assert run(EXAMPLE, 2026) == 3545
example = preimage(EXAMPLE, 2026)
assert [x for lo, hi in example for x in range(lo, hi + 1)] == EXAMPLE_IDS
assert count(example) == 40
root = Path(__file__).resolve().parents[3]
program = (root / "inputs/day11/puzzle_input.txt").read_text()
print("Part 1:", run(program, 2026))
found = preimage(program, 2026)
# Spot check the interval ends (and their neighbours) by running forwards.
for lo, hi in found:
    assert run(program, lo) == run(program, hi) == 2026
    assert run(program, lo - 1) != 2026 and run(program, hi + 1) != 2026
print("intervals:", len(found), "range:", found[0][0], found[-1][1])
print("Part 2:", count(found))
