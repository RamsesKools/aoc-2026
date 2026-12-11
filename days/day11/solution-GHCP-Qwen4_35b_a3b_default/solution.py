"""Day 11: Sprawling Warehouse — run the logistics software on item number 2026."""

import re
import sys
from pathlib import Path

INSTRUCTION = re.compile(
    r"^acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)"
    r"(?: if acc ([<>]) (-?\d+))?$"
)


def parse(source: str):
    program = []
    for line in source.splitlines():
        line = line.strip()
        if not line:
            continue
        m = INSTRUCTION.match(line)
        if not m:
            raise ValueError(f"Unrecognized instruction: {line!r}")
        add, sub, op, y = m.groups()
        if add is not None:
            instruction = ("add", int(add), op, int(y) if y is not None else None)
        else:
            instruction = ("sub", int(sub), op, int(y) if y is not None else None)
        program.append(instruction)
    return program


def run(program, start: int) -> int:
    acc = start
    for kind, value, op, y in program:
        if op == "<" and not (acc < y):
            continue
        if op == ">" and not (acc > y):
            continue
        acc = acc + value if kind == "add" else value - acc
    return acc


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
acc = acc + -359"""


EXAMPLE_SOLUTIONS = {
    412, 415, 416, 421, 422, 423, 424, 429, 430, 433, 438, 441, 442, 447,
    448, 449, 450, 455, 456, 459, 460, 463, 464, 469, 470, 471, 472, 477,
    478, 481, 486, 489, 490, 495, 496, 497, 498, 503, 504, 507,
}


def solution_intervals(program, target: int):
    """Inclusive integer intervals of start values v with run(program, v) == target.

    Invert the program from the last instruction backwards, tracking the set of
    accumulator values that lead to `target`. Unconditional adds shift the set,
    subtractions reflect+shift it, and a guard splits it into a branch where the
    instruction runs (constrained by the condition) and one where it is skipped
    (the condition's complement).
    """
    INF = 1 << 80  # far beyond any value this program can produce

    def norm(intervals):
        merged = []
        for lo, hi in sorted(intervals):
            lo = max(lo, -INF)
            hi = min(hi, INF)
            if lo > hi:
                continue
            if merged and lo <= merged[-1][1] + 1:
                merged[-1] = (merged[-1][0], max(merged[-1][1], hi))
            else:
                merged.append((lo, hi))
        return merged

    required = [(target, target)]
    for kind, value, op, y in reversed(program):
        if kind == "add":
            ran = [(lo - value, hi - value) for lo, hi in required]
        else:
            ran = [(value - hi, value - lo) for lo, hi in required]
        if op is None:
            required = norm(ran)
            continue
        if op == "<":
            ran = [(lo, min(hi, y - 1)) for lo, hi in ran]       # runs when acc < y
            skipped = [(max(lo, y), hi) for lo, hi in required]   # skips when acc >= y
        else:
            ran = [(max(lo, y + 1), hi) for lo, hi in ran]       # runs when acc > y
            skipped = [(lo, min(hi, y)) for lo, hi in required]   # skips when acc <= y
        required = norm(ran + skipped)
    return required


def expand(intervals):
    out = set()
    for lo, hi in intervals:
        out.update(range(lo, hi + 1))
    return out


def count(intervals) -> int:
    return sum(hi - lo + 1 for lo, hi in intervals)


def main() -> None:
    example_program = parse(EXAMPLE)
    # Part One example: item 2026 -> location 3545.
    assert run(example_program, 2026) == 3545, "part one example failed"
    # Part Two example: exactly those 40 location IDs produce 2026.
    assert expand(solution_intervals(example_program, 2026)) == EXAMPLE_SOLUTIONS, \
        "part two example failed"

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day11" / "puzzle_input.txt"
    if "--example" not in sys.argv:
        program = parse(input_path.read_text())
        print("Part 1:", run(program, 2026))
        print("Part 2:", count(solution_intervals(program, 2026)))


if __name__ == "__main__":
    main()