"""Advent of Code 2026, day 11: Sprawling Warehouse.

Part One runs the warehouse logistics software on an item number and reports
the location ID.

Part Two turns it around: every integer location ID whose run ends with the
item number of the hard copy of pi (`2026`) is a solution. Every instruction is
affine with slope +1 or -1, so instead of testing individual location IDs the
set of solutions is pulled back through the instructions in reverse as a union
of integer intervals. A conditional instruction splits into the part that runs
and the part that is skipped, so the count stays exact for negative IDs too.
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path

INSTRUCTION = re.compile(
    r"^acc = (?:(?P<add>acc \+ (?P<addend>-?\d+))"
    r"|(?P<sub>(?P<minuend>-?\d+) - acc))"
    r"(?: if acc (?P<op>[<>]) (?P<limit>-?\d+))?$"
)

ITEM = 2026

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

EXAMPLE_LOCATION = 3545
EXAMPLE_SOLUTIONS = 40


@dataclass(frozen=True)
class Instruction:
    """One line of the software."""

    # `add`: acc = acc + addend, `sub`: acc = minuend - acc
    kind: str
    value: int
    op: str | None  # None when the instruction always runs
    limit: int | None


def parse(text: str) -> list[Instruction]:
    """Turn the software's source into instructions."""
    instructions = []
    for number, line in enumerate(text.splitlines(), start=1):
        line = line.strip()
        if not line:
            continue
        match = INSTRUCTION.match(line)
        if match is None:
            raise ValueError(f"Line {number}: cannot parse {line!r}")
        if match.group("add") is not None:
            kind, value = "add", int(match.group("addend"))
        else:
            kind, value = "sub", int(match.group("minuend"))
        instructions.append(
            Instruction(
                kind=kind,
                value=value,
                op=match.group("op"),
                limit=(int(match.group("limit")) if match.group("op") else None),
            )
        )
    return instructions


def runs(instruction: Instruction, acc: int) -> bool:
    """Should this instruction run with the accumulator at `acc`?"""
    if instruction.op is None:
        return True
    if instruction.op == "<":
        return acc < instruction.limit
    return acc > instruction.limit


def run(instructions: list[Instruction], item: int) -> int:
    """Run the software on item number `item` and return the location ID."""
    acc = item
    for instruction in instructions:
        if runs(instruction, acc):
            acc = acc + instruction.value if instruction.kind == "add" else instruction.value - acc
    return acc


def merge(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Sort intervals and join the touching or overlapping ones."""
    merged: list[tuple[int, int]] = []
    for low, high in sorted(intervals):
        if merged and low <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], high))
        else:
            merged.append((low, high))
    return merged


def locations(instructions: list[Instruction], item: int = ITEM) -> list[tuple[int, int]]:
    """Return every location ID that ends on `item`, as integer intervals."""
    candidates = [(item, item)]
    for instruction in reversed(instructions):
        # Undo the instruction on the candidates, keeping only the values that
        # would have made the instruction run...
        if instruction.kind == "add":
            undone = [(low - instruction.value, high - instruction.value) for low, high in candidates]
        else:
            undone = [(instruction.value - high, instruction.value - low) for low, high in candidates]

        if instruction.op is None:
            candidates = merge(undone)
            continue

        # ... plus the values the instruction skipped, which pass straight
        # through because the instruction did nothing to them.
        limit = instruction.limit
        skipped = []
        for low, high in candidates:
            if instruction.op == "<":
                if high >= limit:
                    skipped.append((max(low, limit), high))
            elif low <= limit:
                skipped.append((low, min(high, limit)))

        if instruction.op == "<":
            running = [(low, min(high, limit - 1)) for low, high in undone if low <= limit - 1]
        else:
            running = [(max(low, limit + 1), high) for low, high in undone if high >= limit + 1]
        candidates = merge(running + skipped)
    return candidates


def main(argv: list[str]) -> int:
    root = Path(__file__).resolve().parents[3]
    input_path = Path(argv[1]) if len(argv) > 1 else root / "inputs/day11/puzzle_input.txt"

    # Check both parts against the example in the puzzle text first.
    example = parse(EXAMPLE)
    location = run(example, ITEM)
    found = locations(example, ITEM)
    count = sum(high - low + 1 for low, high in found)
    print(f"Example: item {ITEM} -> location {location} (expected {EXAMPLE_LOCATION})")
    print(f"Example: {count} location IDs produce item {ITEM} (expected {EXAMPLE_SOLUTIONS})")
    if location != EXAMPLE_LOCATION or count != EXAMPLE_SOLUTIONS:
        print("Example does not match, refusing to run the puzzle input.", file=sys.stderr)
        return 1

    instructions = parse(input_path.read_text())
    print(f"Read {len(instructions)} instructions from {input_path}")
    print(f"Item {ITEM} -> location {run(instructions, ITEM)}")

    intervals = locations(instructions, ITEM)
    total = sum(high - low + 1 for low, high in intervals)
    print(f"Part Two: {total} location IDs produce item {ITEM}")
    print(f"  in {len(intervals)} intervals, from {intervals[0][0]} to {intervals[-1][1]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
