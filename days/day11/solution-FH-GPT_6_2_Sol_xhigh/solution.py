import re
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path


INPUT = Path(__file__).resolve().parents[3] / "inputs/day11/puzzle_input.txt"
INSTRUCTION = re.compile(
    r"acc = (?:acc \+ (?P<add>[+-]?\d+)|(?P<reflect>[+-]?\d+) - acc)"
    r"(?: if acc (?P<comparison>[<>]) (?P<threshold>[+-]?\d+))?"
)


@dataclass(frozen=True)
class Instruction:
    slope: int
    offset: int
    condition: tuple[str, int] | None = None

    def apply(self, acc: int) -> int:
        if self.condition is not None:
            comparison, threshold = self.condition
            if comparison == "<" and acc >= threshold:
                return acc
            if comparison == ">" and acc <= threshold:
                return acc
        return self.slope * acc + self.offset


def parse_program(text: str) -> list[Instruction]:
    program = []
    for number, line in enumerate(text.splitlines(), start=1):
        line = line.strip()
        if not line:
            continue
        match = INSTRUCTION.fullmatch(line)
        if match is None:
            raise ValueError(f"Invalid instruction on line {number}: {line!r}")
        add, reflect, comparison, threshold = match.groups()
        condition = None if comparison is None else (comparison, int(threshold))
        slope, offset = (1, int(add)) if add is not None else (-1, int(reflect))
        program.append(Instruction(slope, offset, condition))
    return program


def run(program: Iterable[Instruction], initial: int) -> int:
    acc = initial
    for instruction in program:
        acc = instruction.apply(acc)
    return acc


# A half-open integer interval and the number of initial locations per value.
# None is an unbounded endpoint. Intervals of count zero are omitted.
Span = tuple[int | None, int | None, int]


def advance_counts(spans: list[Span], instruction: Instruction) -> list[Span]:
    """Split at the condition, apply the instruction, and add overlapping counts."""
    changes: dict[int, int] = defaultdict(int)
    left_count = 0

    def place(lo: int | None, hi: int | None, count: int, execute: bool) -> None:
        nonlocal left_count
        if execute:
            offset = instruction.offset
            if instruction.slope == 1:
                lo = None if lo is None else lo + offset
                hi = None if hi is None else hi + offset
            else:
                # Reflection sends [lo, hi) to [offset - hi + 1, offset - lo + 1).
                lo, hi = (
                    None if hi is None else offset - hi + 1,
                    None if lo is None else offset - lo + 1,
                )
        if lo is None:
            left_count += count
        else:
            changes[lo] += count
        if hi is not None:
            changes[hi] -= count

    if instruction.condition is None:
        for lo, hi, count in spans:
            place(lo, hi, count, True)
    else:
        comparison, threshold = instruction.condition
        cut = threshold if comparison == "<" else threshold + 1
        for lo, hi, count in spans:
            if lo is None or lo < cut:
                place(lo, cut if hi is None else min(hi, cut), count, comparison == "<")
            if hi is None or hi > cut:
                place(cut if lo is None else max(lo, cut), hi, count, comparison == ">")

    # A boundary away from the cut is moved only once. The cut contributes at
    # most two new boundaries, so there are O(len(program)) boundaries overall.
    result: list[Span] = []
    lo, count = None, left_count
    for hi, delta in sorted(changes.items()):
        if delta == 0:
            continue
        if count:
            result.append((lo, hi, count))
        lo, count = hi, count + delta
    if count:
        result.append((lo, None, count))
    return result


def count_locations(program: Iterable[Instruction], item: int) -> int:
    spans: list[Span] = [(None, None, 1)]
    for instruction in program:
        spans = advance_counts(spans, instruction)
    return next(
        (count for lo, hi, count in spans
         if (lo is None or lo <= item) and (hi is None or item < hi)),
        0,
    )


def main() -> None:
    program = parse_program(INPUT.read_text())
    print(run(program, 2026))
    print(count_locations(program, 2026))


if __name__ == "__main__":
    main()
