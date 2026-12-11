from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re

LINE_RE = re.compile(
    r"^acc = (?:(acc \+ (-?\d+))|((-?\d+) - acc))(?: if acc ([<>]) (-?\d+))?$"
)


@dataclass(frozen=True)
class Instruction:
    op: str  # "+" for acc + x, "-" for x - acc
    x: int
    cond_op: str | None = None  # "<" or ">" or None
    cond_y: int | None = None

    def apply(self, acc: int) -> int:
        if self.cond_op == "<" and not (acc < self.cond_y):  # type: ignore[operator]
            return acc
        if self.cond_op == ">" and not (acc > self.cond_y):  # type: ignore[operator]
            return acc
        if self.op == "+":
            return acc + self.x
        return self.x - acc


def parse(text: str) -> list[Instruction]:
    instructions: list[Instruction] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        match = LINE_RE.match(line)
        if not match:
            raise ValueError(f"Unrecognized instruction: {line!r}")
        if match.group(1) is not None:
            op = "+"
            x = int(match.group(2))
        else:
            op = "-"
            x = int(match.group(4))
        cond_op = match.group(5)
        cond_y = int(match.group(6)) if match.group(6) is not None else None
        instructions.append(Instruction(op=op, x=x, cond_op=cond_op, cond_y=cond_y))
    return instructions


def run(instructions: list[Instruction], start: int) -> int:
    acc = start
    for instr in instructions:
        acc = instr.apply(acc)
    return acc


def _merge_intervals(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    if not intervals:
        return []
    intervals.sort()
    merged = [intervals[0]]
    for left, right in intervals[1:]:
        prev_left, prev_right = merged[-1]
        if left <= prev_right + 1:
            if right > prev_right:
                merged[-1] = (prev_left, right)
        else:
            merged.append((left, right))
    return merged


def _preimage(
    intervals: list[tuple[int, int]], instr: Instruction
) -> list[tuple[int, int]]:
    out: list[tuple[int, int]] = []
    op = instr.op
    x = instr.x
    cond_op = instr.cond_op
    y = instr.cond_y

    if cond_op is None:
        if op == "+":
            out = [(left - x, right - x) for left, right in intervals]
        else:
            out = [(x - right, x - left) for left, right in intervals]
    elif cond_op == "<":
        assert y is not None
        ym1 = y - 1
        for left, right in intervals:
            if right >= y:
                out.append((left if left > y else y, right))
            if op == "+":
                tl, tr = left - x, right - x
            else:
                tl, tr = x - right, x - left
            if tl <= ym1:
                out.append((tl, tr if tr < ym1 else ym1))
    else:
        assert y is not None
        yp1 = y + 1
        for left, right in intervals:
            if left <= y:
                out.append((left, right if right < y else y))
            if op == "+":
                tl, tr = left - x, right - x
            else:
                tl, tr = x - right, x - left
            if tr >= yp1:
                out.append((tl if tl > yp1 else yp1, tr))

    return _merge_intervals(out)


def find_preimage_intervals(
    instructions: list[Instruction], target: int = 2026
) -> list[tuple[int, int]]:
    intervals = [(target, target)]
    for instr in reversed(instructions):
        intervals = _preimage(intervals, instr)
    return intervals


def solve_part1(text: str, item: int = 2026) -> int:
    return run(parse(text), item)


def solve_part2(text: str, target: int = 2026) -> int:
    intervals = find_preimage_intervals(parse(text), target)
    return sum(right - left + 1 for left, right in intervals)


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


def test_examples() -> None:
    assert run(parse("acc = acc + -3\nacc = 93 - acc"), 11) == 85
    assert (
        run(
            parse("acc = acc + 10 if acc < 100\nacc = acc + 10 if acc < 100"),
            90,
        )
        == 100
    )
    assert solve_part1(EXAMPLE, 2026) == 3545
    ex_intervals = find_preimage_intervals(parse(EXAMPLE), 2026)
    ex_ids = [val for left, right in ex_intervals for val in range(left, right + 1)]
    assert ex_ids == [
        412, 415, 416, 421, 422, 423, 424, 429, 430, 433, 438, 441, 442, 447,
        448, 449, 450, 455, 456, 459, 460, 463, 464, 469, 470, 471, 472, 477,
        478, 481, 486, 489, 490, 495, 496, 497, 498, 503, 504, 507,
    ]
    assert solve_part2(EXAMPLE, 2026) == 40


def main() -> None:
    test_examples()
    input_path = Path("inputs/day11/puzzle_input.txt")
    text = input_path.read_text(encoding="utf-8")
    instructions = parse(text)
    assert len(instructions) == len([l for l in text.splitlines() if l.strip()])
    part1 = run(instructions, 2026)
    part2_intervals = find_preimage_intervals(instructions, 2026)
    part2 = sum(right - left + 1 for left, right in part2_intervals)
    print(f"Part 1: {part1}")
    print(f"Part 2: {part2}")


if __name__ == "__main__":
    main()
