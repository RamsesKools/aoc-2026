"""Advent of Code 2026, day 11: Sprawling Warehouse."""

import re
from collections import defaultdict
from math import inf
from pathlib import Path
from typing import NamedTuple

INPUT = Path(__file__).parents[3] / "inputs" / "day11" / "puzzle_input.txt"
ITEM = 2026

LINE = re.compile(
    r"acc = (?:acc \+ (?P<add>-?\d+)|(?P<sub>-?\d+) - acc)"
    r"(?: if acc (?P<op>[<>]) (?P<limit>-?\d+))?"
)


class Instruction(NamedTuple):
    """`acc = sign * acc + x`, optionally guarded by `acc <op> limit`."""

    sign: int
    x: int
    op: str | None
    limit: int

    def applies(self, acc: int) -> bool:
        if self.op is None:
            return True
        return acc < self.limit if self.op == "<" else acc > self.limit


def parse(text: str) -> list[Instruction]:
    program = []
    for line in text.strip().splitlines():
        match = LINE.fullmatch(line.strip())
        if match is None:
            raise ValueError(f"cannot parse instruction: {line!r}")
        sign, x = (1, match["add"]) if match["add"] is not None else (-1, match["sub"])
        program.append(Instruction(sign, int(x), match["op"], int(match["limit"] or 0)))
    return program


def run(program: list[Instruction], acc: int) -> int:
    for instruction in program:
        if instruction.applies(acc):
            acc = instruction.sign * acc + instruction.x
    return acc


def part1(text: str) -> int:
    return run(parse(text), ITEM)


# Inclusive range of accumulator values, with how many start values reach each of them.
# The outer bounds are +-inf, all other bounds are exact ints.
Segment = tuple[float, float, int]


def merge(segments: list[Segment]) -> list[Segment]:
    """Add up overlapping segments into sorted, disjoint ones."""
    change: defaultdict[float, int] = defaultdict(int)
    for lo, hi, count in segments:
        change[lo] += count
        change[hi + 1] -= count
    merged = []
    count = 0
    bounds = sorted(bound for bound, delta in change.items() if delta)
    for lo, after in zip(bounds, bounds[1:]):
        count += change[lo]
        if count:
            merged.append((lo, after - 1, count))
    return merged


def step(instruction: Instruction, segments: list[Segment]) -> list[Segment]:
    """Push all segments through one instruction."""
    sign, x, op, limit = instruction
    run_lo = limit + 1 if op == ">" else -inf
    run_hi = limit - 1 if op == "<" else inf
    result = []
    for lo, hi, count in segments:
        a, b = max(lo, run_lo), min(hi, run_hi)
        if a <= b:
            result.append((a + x, b + x, count) if sign == 1 else (x - b, x - a, count))
        if op == "<" and hi >= limit:
            result.append((max(lo, limit), hi, count))
        elif op == ">" and lo <= limit:
            result.append((lo, min(hi, limit), count))
    return merge(result)


def count_sources(program: list[Instruction], target: int) -> int:
    """Count the integers for which the program ends with `target`."""
    segments: list[Segment] = [(-inf, inf, 1)]
    for instruction in program:
        segments = step(instruction, segments)
    return sum(count for lo, hi, count in segments if lo <= target <= hi)


def part2(text: str) -> int:
    return count_sources(parse(text), ITEM)


if __name__ == "__main__":
    puzzle_input = INPUT.read_text()
    print("Part 1:", part1(puzzle_input))
    print("Part 2:", part2(puzzle_input))
