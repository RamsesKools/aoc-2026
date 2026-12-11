from dataclasses import dataclass
from pathlib import Path
from typing import Literal


@dataclass(frozen=True)
class Instruction:
    op: Literal["add", "sub_from"]
    val: int
    cond_op: Literal["<", ">"] | None = None
    cond_val: int | None = None


def parse_program(text: str) -> list[Instruction]:
    instructions: list[Instruction] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue

        cond_op: Literal["<", ">"] | None = None
        cond_val: int | None = None
        if " if " in line:
            expr_part, cond_part = line.split(" if ", 1)
            cond_tokens = cond_part.split()
            assert len(cond_tokens) == 3 and cond_tokens[0] == "acc"
            assert cond_tokens[1] in ("<", ">")
            cond_op = "<" if cond_tokens[1] == "<" else ">"
            cond_val = int(cond_tokens[2])
        else:
            expr_part = line

        assert expr_part.startswith("acc = ")
        rhs = expr_part[len("acc = ") :]
        tokens = rhs.split()
        assert len(tokens) == 3
        if tokens[0] == "acc" and tokens[1] == "+":
            instructions.append(Instruction("add", int(tokens[2]), cond_op, cond_val))
        elif tokens[1] == "-" and tokens[2] == "acc":
            instructions.append(Instruction("sub_from", int(tokens[0]), cond_op, cond_val))
        else:
            raise ValueError(f"Unrecognized instruction: {raw_line}")

    return instructions


def run_program(instructions: list[Instruction], initial_acc: int) -> int:
    acc = initial_acc
    for inst in instructions:
        if inst.cond_op == "<" and not (acc < inst.cond_val):  # type: ignore[operator]
            continue
        if inst.cond_op == ">" and not (acc > inst.cond_val):  # type: ignore[operator]
            continue

        if inst.op == "add":
            acc = acc + inst.val
        else:
            acc = inst.val - acc
    return acc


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
    intervals: list[tuple[int, int]], inst: Instruction
) -> list[tuple[int, int]]:
    out: list[tuple[int, int]] = []
    for lo, hi in intervals:
        if inst.cond_op is None:
            if inst.op == "add":
                out.append((lo - inst.val, hi - inst.val))
            else:
                out.append((inst.val - hi, inst.val - lo))
        elif inst.cond_op == "<":
            assert inst.cond_val is not None
            id_lo = max(lo, inst.cond_val)
            if id_lo <= hi:
                out.append((id_lo, hi))
            if inst.op == "add":
                b_lo, b_hi = lo - inst.val, min(hi - inst.val, inst.cond_val - 1)
            else:
                b_lo, b_hi = inst.val - hi, min(inst.val - lo, inst.cond_val - 1)
            if b_lo <= b_hi:
                out.append((b_lo, b_hi))
        else:
            assert inst.cond_val is not None
            id_hi = min(hi, inst.cond_val)
            if lo <= id_hi:
                out.append((lo, id_hi))
            if inst.op == "add":
                b_lo, b_hi = max(lo - inst.val, inst.cond_val + 1), hi - inst.val
            else:
                b_lo, b_hi = max(inst.val - hi, inst.cond_val + 1), inst.val - lo
            if b_lo <= b_hi:
                out.append((b_lo, b_hi))
    return merge_intervals(out)


def find_preimage_intervals(
    instructions: list[Instruction], target: int = 2026
) -> list[tuple[int, int]]:
    intervals = [(target, target)]
    for inst in reversed(instructions):
        intervals = preimage_step(intervals, inst)
    return intervals


def solve_part1(text: str, initial_acc: int = 2026) -> int:
    program = parse_program(text)
    return run_program(program, initial_acc)


def solve_part2(text: str, target: int = 2026) -> int:
    program = parse_program(text)
    intervals = find_preimage_intervals(program, target)
    return sum(hi - lo + 1 for lo, hi in intervals)


def test_examples() -> None:
    example = """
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
    assert solve_part1(example, 2026) == 3545
    assert solve_part2(example, 2026) == 40
    expected_example_ids = [
        412, 415, 416, 421, 422, 423, 424, 429, 430, 433, 438, 441, 442, 447,
        448, 449, 450, 455, 456, 459, 460, 463, 464, 469, 470, 471, 472, 477,
        478, 481, 486, 489, 490, 495, 496, 497, 498, 503, 504, 507,
    ]
    intervals = find_preimage_intervals(parse_program(example), 2026)
    actual_ids = [x for lo, hi in intervals for x in range(lo, hi + 1)]
    assert actual_ids == expected_example_ids


def main() -> None:
    test_examples()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day11" / "puzzle_input.txt"
    text = input_path.read_text(encoding="utf-8")
    part1_ans = solve_part1(text, 2026)
    part2_ans = solve_part2(text, 2026)
    print(f"Part 1: {part1_ans}")
    print(f"Part 2: {part2_ans}")


if __name__ == "__main__":
    main()
