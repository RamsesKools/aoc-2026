from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re

INSTRUCTION_RE = re.compile(
    r"^acc = (?:(acc \+ (-?\d+))|((-?\d+) - acc))(?: if acc ([<>]) (-?\d+))?$"
)

Interval = tuple[int, int]


@dataclass(frozen=True)
class Instruction:
    op: str  # "add" or "sub_from"
    operand: int
    cond_op: str | None = None  # "<", ">", or None
    cond_val: int | None = None

    def apply(self, acc: int) -> int:
        if self.cond_op == "<":
            assert self.cond_val is not None
            if not (acc < self.cond_val):
                return acc
        elif self.cond_op == ">":
            assert self.cond_val is not None
            if not (acc > self.cond_val):
                return acc
        elif self.cond_op is not None:
            raise ValueError(f"Unknown condition operator: {self.cond_op}")

        if self.op == "add":
            return acc + self.operand
        if self.op == "sub_from":
            return self.operand - acc
        raise ValueError(f"Unknown operation: {self.op}")


def parse_program(text: str) -> list[Instruction]:
    instructions: list[Instruction] = []
    for line_num, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip()
        if not line:
            continue
        match = INSTRUCTION_RE.match(line)
        if not match:
            raise ValueError(f"Invalid instruction on line {line_num}: {raw_line!r}")
        add_expr, add_val, sub_expr, sub_val, cond_op, cond_val = match.groups()
        if add_expr is not None:
            op = "add"
            operand = int(add_val)
        elif sub_expr is not None:
            op = "sub_from"
            operand = int(sub_val)
        else:
            raise ValueError(f"Unrecognized operation on line {line_num}: {raw_line!r}")

        instructions.append(
            Instruction(
                op=op,
                operand=operand,
                cond_op=cond_op,
                cond_val=int(cond_val) if cond_val is not None else None,
            )
        )
    return instructions


def run_program(instructions: list[Instruction], initial_acc: int) -> int:
    acc = initial_acc
    for inst in instructions:
        acc = inst.apply(acc)
    return acc


def merge_intervals(intervals: list[Interval]) -> list[Interval]:
    if not intervals:
        return []
    intervals.sort()
    merged: list[Interval] = [intervals[0]]
    for start, end in intervals[1:]:
        last_start, last_end = merged[-1]
        if start <= last_end + 1:
            if end > last_end:
                merged[-1] = (last_start, end)
        else:
            merged.append((start, end))
    return merged


def step_preimage_intervals(
    inst: Instruction, target_intervals: list[Interval]
) -> list[Interval]:
    """Return merged inclusive integer intervals of inputs mapping into target_intervals."""
    out: list[Interval] = []
    op, k, cond_op, cond_val = inst.op, inst.operand, inst.cond_op, inst.cond_val

    for a, b in target_intervals:
        if cond_op is None:
            if op == "add":
                out.append((a - k, b - k))
            else:
                out.append((k - b, k - a))
        elif cond_op == "<":
            assert cond_val is not None
            # Condition holds: x <= cond_val - 1, operation applied
            if op == "add":
                l1, r1 = a - k, min(b - k, cond_val - 1)
            else:
                l1, r1 = k - b, min(k - a, cond_val - 1)
            if l1 <= r1:
                out.append((l1, r1))

            # Condition does not hold: x >= cond_val, accumulator unchanged
            l2, r2 = max(a, cond_val), b
            if l2 <= r2:
                out.append((l2, r2))
        elif cond_op == ">":
            assert cond_val is not None
            # Condition holds: x >= cond_val + 1, operation applied
            if op == "add":
                l1, r1 = max(a - k, cond_val + 1), b - k
            else:
                l1, r1 = max(k - b, cond_val + 1), k - a
            if l1 <= r1:
                out.append((l1, r1))

            # Condition does not hold: x <= cond_val, accumulator unchanged
            l2, r2 = a, min(b, cond_val)
            if l2 <= r2:
                out.append((l2, r2))
        else:
            raise ValueError(f"Unknown condition operator: {cond_op}")

    return merge_intervals(out)


def find_preimage_intervals(
    instructions: list[Instruction], target: int
) -> list[Interval]:
    intervals: list[Interval] = [(target, target)]
    for inst in reversed(instructions):
        intervals = step_preimage_intervals(inst, intervals)
    return intervals


def solve_part1(text: str) -> int:
    program = parse_program(text)
    return run_program(program, 2026)


def solve_part2(text: str) -> int:
    program = parse_program(text)
    intervals = find_preimage_intervals(program, 2026)
    return sum(end - start + 1 for start, end in intervals)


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
    # Inline examples from Part 1
    inline1 = parse_program("acc = acc + -3\nacc = 93 - acc")
    assert run_program([inline1[0]], 11) == 8
    assert run_program(inline1, 11) == 85

    inline2 = parse_program("acc = acc + 10 if acc < 100")
    assert run_program(inline2, 90) == 100
    assert run_program(inline2, 100) == 100

    # Full example from Part 1 & Part 2
    assert solve_part1(EXAMPLE_PROGRAM) == 3545
    assert solve_part2(EXAMPLE_PROGRAM) == 40

    ex_program = parse_program(EXAMPLE_PROGRAM)
    ex_intervals = find_preimage_intervals(ex_program, 2026)
    ex_points = [x for a, b in ex_intervals for x in range(a, b + 1)]
    assert ex_points == EXAMPLE_PART2_LOCATIONS


def main() -> None:
    run_self_tests()
    repo_root = Path(__file__).resolve().parents[3]
    input_path = repo_root / "inputs" / "day11" / "puzzle_input.txt"
    puzzle_text = input_path.read_text(encoding="utf-8")
    part1_ans = solve_part1(puzzle_text)
    part2_ans = solve_part2(puzzle_text)
    print(f"Part 1: {part1_ans}")
    print(f"Part 2: {part2_ans}")


if __name__ == "__main__":
    main()
