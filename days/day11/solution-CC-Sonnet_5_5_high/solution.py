"""Advent of Code 2026, day 11: Sprawling Warehouse."""

import re
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[3]
INPUT = ROOT / "inputs" / "day11" / "puzzle_input.txt"

LINE = re.compile(
    r"acc = (?:acc \+ (?P<add>-?\d+)|(?P<sub>-?\d+) - acc)"
    r"(?: if acc (?P<op>[<>]) (?P<limit>-?\d+))?"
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

EXAMPLE_IDS = [
    412, 415, 416, 421, 422, 423, 424, 429, 430, 433, 438, 441, 442, 447,
    448, 449, 450, 455, 456, 459, 460, 463, 464, 469, 470, 471, 472, 477,
    478, 481, 486, 489, 490, 495, 496, 497, 498, 503, 504, 507,
]


class Instruction(NamedTuple):
    sign: int  # +1 for "acc + X", -1 for "X - acc"
    value: int
    op: str | None
    limit: int | None


def parse(text: str) -> list[Instruction]:
    program = []
    for line in text.strip().splitlines():
        match = LINE.fullmatch(line.strip())
        if not match:
            raise ValueError(f"unparsable line: {line!r}")
        add, sub, op, limit = match.group("add", "sub", "op", "limit")
        program.append(
            Instruction(
                sign=1 if add is not None else -1,
                value=int(add if add is not None else sub),
                op=op,
                limit=None if limit is None else int(limit),
            )
        )
    return program


def run(program: list[Instruction], acc: int) -> int:
    for sign, value, op, limit in program:
        if op == "<" and not acc < limit:
            continue
        if op == ">" and not acc > limit:
            continue
        acc = value + sign * acc
    return acc


Interval = tuple[int, int]  # inclusive on both ends


def merge(intervals: list[Interval]) -> list[Interval]:
    merged: list[Interval] = []
    for low, high in sorted(intervals):
        if merged and low <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], high))
        else:
            merged.append((low, high))
    return merged


def preimage(instruction: Instruction, targets: list[Interval]) -> list[Interval]:
    """All values of acc that end up in `targets` after this instruction."""
    sign, value, op, limit = instruction
    result = []
    for low, high in targets:
        # Values for which the instruction would land in [low, high].
        if sign == 1:
            start, end = low - value, high - value
        else:
            start, end = value - high, value - low
        # Clip to where it actually runs; where it doesn't, acc is unchanged.
        if op == "<":
            end = min(end, limit - 1)
            if high >= limit:
                result.append((max(low, limit), high))
        elif op == ">":
            start = max(start, limit + 1)
            if low <= limit:
                result.append((low, min(high, limit)))
        if start <= end:
            result.append((start, end))
    return merge(result)


def sources(program: list[Instruction], output: int) -> list[Interval]:
    """All starting values for which the program ends with `output`."""
    targets = [(output, output)]
    for instruction in reversed(program):
        targets = preimage(instruction, targets)
    return targets


def part1(program: list[Instruction]) -> int:
    return run(program, 2026)


def part2(program: list[Instruction]) -> int:
    return sum(high - low + 1 for low, high in sources(program, 2026))


if __name__ == "__main__":
    example = parse(EXAMPLE)
    assert part1(example) == 3545
    assert [x for a, b in sources(example, 2026) for x in range(a, b + 1)] == EXAMPLE_IDS
    assert part2(example) == 40

    program = parse(INPUT.read_text())
    print("Part 1:", part1(program))
    print("Part 2:", part2(program))
