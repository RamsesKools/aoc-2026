from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

LINE_RE = re.compile(
    r"^acc = (?:(acc \+ (-?\d+))|((-?\d+) - acc))(?: if acc ([<>]) (-?\d+))?$"
)


@dataclass(frozen=True)
class Instruction:
    kind: str  # "add" or "sub"
    val: int
    cond_op: str | None = None  # "<" or ">"
    cond_val: int | None = None

    def apply(self, acc: int) -> int:
        if self.cond_op == "<" and not (acc < self.cond_val):
            return acc
        if self.cond_op == ">" and not (acc > self.cond_val):
            return acc
        if self.kind == "add":
            return acc + self.val
        return self.val - acc


def parse_program(text: str) -> list[Instruction]:
    instructions: list[Instruction] = []
    for lineno, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line:
            continue
        m = LINE_RE.match(line)
        if not m:
            raise ValueError(f"Unexpected instruction format on line {lineno}: {line!r}")
        if m.group(1) is not None:
            kind = "add"
            val = int(m.group(2))
        else:
            kind = "sub"
            val = int(m.group(4))
        cond_op = m.group(5)
        cond_val = int(m.group(6)) if m.group(6) is not None else None
        instructions.append(Instruction(kind=kind, val=val, cond_op=cond_op, cond_val=cond_val))
    return instructions


def run_program(program: list[Instruction], initial_acc: int) -> int:
    acc = initial_acc
    for inst in program:
        acc = inst.apply(acc)
    return acc


def merge_intervals(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    if not intervals:
        return []
    intervals.sort()
    merged = [intervals[0]]
    for lo, hi in intervals[1:]:
        prev_lo, prev_hi = merged[-1]
        if lo <= prev_hi + 1:
            if hi > prev_hi:
                merged[-1] = (prev_lo, hi)
        else:
            merged.append((lo, hi))
    return merged


def preimage_step(
    intervals: list[tuple[int, int]], inst: Instruction
) -> list[tuple[int, int]]:
    val = inst.val
    kind = inst.kind
    cond_op = inst.cond_op

    if cond_op is None:
        if kind == "add":
            return [(lo - val, hi - val) for lo, hi in intervals]
        return [(val - hi, val - lo) for lo, hi in reversed(intervals)]

    cond_val = inst.cond_val
    assert cond_val is not None
    out: list[tuple[int, int]] = []
    for lo, hi in intervals:
        if kind == "add":
            a_lo, a_hi = lo - val, hi - val
        else:
            a_lo, a_hi = val - hi, val - lo

        if cond_op == "<":
            if a_hi >= cond_val:
                a_hi = cond_val - 1
            b_lo = lo if lo >= cond_val else cond_val
            b_hi = hi
        else:
            if a_lo <= cond_val:
                a_lo = cond_val + 1
            b_lo = lo
            b_hi = hi if hi <= cond_val else cond_val

        if a_lo <= a_hi:
            out.append((a_lo, a_hi))
        if b_lo <= b_hi:
            out.append((b_lo, b_hi))
    return merge_intervals(out)


def preimage_intervals(program: list[Instruction], target: int) -> list[tuple[int, int]]:
    intervals = [(target, target)]
    for inst in reversed(program):
        intervals = preimage_step(intervals, inst)
    return intervals


def solve_part1(text: str) -> int:
    program = parse_program(text)
    return run_program(program, 2026)


def solve_part2(text: str) -> int:
    program = parse_program(text)
    intervals = preimage_intervals(program, 2026)
    return sum(hi - lo + 1 for lo, hi in intervals)


EXAMPLE_1 = """\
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

EXAMPLE_2_LOCATIONS = [
    412, 415, 416, 421, 422, 423, 424, 429, 430, 433, 438, 441, 442, 447,
    448, 449, 450, 455, 456, 459, 460, 463, 464, 469, 470, 471, 472, 477,
    478, 481, 486, 489, 490, 495, 496, 497, 498, 503, 504, 507,
]


def run_tests() -> None:
    p_micro = parse_program("acc = acc + -3\nacc = 93 - acc")
    assert run_program(p_micro, 11) == 85

    p_cond = parse_program("acc = acc + 10 if acc < 100\nacc = acc + 10 if acc < 100")
    assert run_program(p_cond, 90) == 100

    assert solve_part1(EXAMPLE_1) == 3545

    ex_prog = parse_program(EXAMPLE_1)
    ex_ivs = preimage_intervals(ex_prog, 2026)
    ex_pts = [x for lo, hi in ex_ivs for x in range(lo, hi + 1)]
    assert ex_pts == EXAMPLE_2_LOCATIONS
    assert solve_part2(EXAMPLE_1) == 40


def main() -> None:
    run_tests()
    input_path = Path("inputs/day11/puzzle_input.txt")
    text = input_path.read_text(encoding="utf-8")
    print(f"Part 1: {solve_part1(text)}")
    print(f"Part 2: {solve_part2(text)}")


if __name__ == "__main__":
    main()
