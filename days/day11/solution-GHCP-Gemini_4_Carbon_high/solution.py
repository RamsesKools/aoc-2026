from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re


LINE_RE = re.compile(
    r"^acc = (?:(acc \+ (-?\d+))|((-?\d+) - acc))(?: if acc ([<>]) (-?\d+))?$"
)


@dataclass(frozen=True)
class Instruction:
    op: str  # "add" for acc + X, "reflect" for X - acc
    val: int
    cond_op: str | None = None  # "<", ">", or None
    cond_val: int | None = None

    def apply(self, acc: int) -> int:
        if self.cond_op == "<" and not (acc < self.cond_val):  # type: ignore[operator]
            return acc
        if self.cond_op == ">" and not (acc > self.cond_val):  # type: ignore[operator]
            return acc
        if self.op == "add":
            return acc + self.val
        return self.val - acc


def parse_program(text: str) -> list[Instruction]:
    instructions: list[Instruction] = []
    for raw_line in text.strip().splitlines():
        line = raw_line.strip()
        if not line:
            continue
        m = LINE_RE.match(line)
        if not m:
            raise ValueError(f"Unrecognized instruction: {line!r}")
        if m.group(1) is not None:
            op = "add"
            val = int(m.group(2))
        else:
            op = "reflect"
            val = int(m.group(4))
        cond_op = m.group(5)
        cond_val = int(m.group(6)) if m.group(6) is not None else None
        instructions.append(Instruction(op=op, val=val, cond_op=cond_op, cond_val=cond_val))
    return instructions


def run_program(instructions: list[Instruction], initial_acc: int) -> int:
    acc = initial_acc
    for inst in instructions:
        acc = inst.apply(acc)
    return acc


def solve_part1(text: str) -> int:
    return run_program(parse_program(text), 2026)


def merge_intervals(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    if not intervals:
        return []
    intervals.sort()
    merged = [intervals[0]]
    for lo, hi in intervals[1:]:
        prev_lo, prev_hi = merged[-1]
        if lo <= prev_hi + 1:
            merged[-1] = (prev_lo, max(prev_hi, hi))
        else:
            merged.append((lo, hi))
    return merged


def preimage_step(
    inst: Instruction, target_intervals: list[tuple[int, int]]
) -> list[tuple[int, int]]:
    preimages: list[tuple[int, int]] = []
    for lo, hi in target_intervals:
        if inst.cond_op is None:
            if inst.op == "add":
                preimages.append((lo - inst.val, hi - inst.val))
            else:
                preimages.append((inst.val - hi, inst.val - lo))
        elif inst.cond_op == "<":
            y = inst.cond_val
            assert y is not None
            # Condition false (acc >= y): output = acc
            false_lo, false_hi = max(lo, y), hi
            if false_lo <= false_hi:
                preimages.append((false_lo, false_hi))
            # Condition true (acc <= y - 1): output = op(acc)
            if inst.op == "add":
                true_lo, true_hi = lo - inst.val, min(hi - inst.val, y - 1)
            else:
                true_lo, true_hi = inst.val - hi, min(inst.val - lo, y - 1)
            if true_lo <= true_hi:
                preimages.append((true_lo, true_hi))
        elif inst.cond_op == ">":
            y = inst.cond_val
            assert y is not None
            # Condition false (acc <= y): output = acc
            false_lo, false_hi = lo, min(hi, y)
            if false_lo <= false_hi:
                preimages.append((false_lo, false_hi))
            # Condition true (acc >= y + 1): output = op(acc)
            if inst.op == "add":
                true_lo, true_hi = max(lo - inst.val, y + 1), hi - inst.val
            else:
                true_lo, true_hi = max(inst.val - hi, y + 1), inst.val - lo
            if true_lo <= true_hi:
                preimages.append((true_lo, true_hi))
    return merge_intervals(preimages)


def find_preimage_intervals(
    instructions: list[Instruction], target: int = 2026
) -> list[tuple[int, int]]:
    intervals = [(target, target)]
    for inst in reversed(instructions):
        intervals = preimage_step(inst, intervals)
    return intervals


def solve_part2(text: str) -> int:
    intervals = find_preimage_intervals(parse_program(text), 2026)
    return sum(hi - lo + 1 for lo, hi in intervals)


EXAMPLE_PROGRAM = """\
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

EXAMPLE_PART2_LOCATIONS = [
    412, 415, 416, 421, 422, 423, 424, 429, 430, 433, 438, 441, 442, 447,
    448, 449, 450, 455, 456, 459, 460, 463, 464, 469, 470, 471, 472, 477,
    478, 481, 486, 489, 490, 495, 496, 497, 498, 503, 504, 507,
]


def run_self_tests() -> None:
    snippet1 = parse_program("acc = acc + -3\nacc = 93 - acc")
    assert run_program(snippet1, 11) == 85

    snippet2 = parse_program("acc = acc + 10 if acc < 100")
    assert run_program(snippet2, 90) == 100
    assert run_program(snippet2, 100) == 100

    assert solve_part1(EXAMPLE_PROGRAM) == 3545

    ex_insts = parse_program(EXAMPLE_PROGRAM)
    ex_intervals = find_preimage_intervals(ex_insts, 2026)
    ex_points = [x for lo, hi in ex_intervals for x in range(lo, hi + 1)]
    assert ex_points == EXAMPLE_PART2_LOCATIONS
    assert solve_part2(EXAMPLE_PROGRAM) == 40
    brute_points = [x for x in range(-5000, 5001) if run_program(ex_insts, x) == 2026]
    assert brute_points == EXAMPLE_PART2_LOCATIONS


def main() -> None:
    run_self_tests()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day11" / "puzzle_input.txt"
    puzzle_text = input_path.read_text(encoding="utf-8")
    part1 = solve_part1(puzzle_text)
    part2 = solve_part2(puzzle_text)
    print(f"Part 1: {part1}")
    print(f"Part 2: {part2}")


if __name__ == "__main__":
    main()
