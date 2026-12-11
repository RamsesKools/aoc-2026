from __future__ import annotations

import argparse
from pathlib import Path
import re


INSTRUCTION = re.compile(
    r"acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?"
)
DEFAULT_INPUT = Path(__file__).resolve().parents[3] / "inputs/day11/puzzle_input.txt"


def parse_program(text: str) -> list[tuple[int, int, str | None, int | None]]:
    instructions = []
    for line in text.splitlines():
        match = INSTRUCTION.fullmatch(line)
        if match is None:
            raise ValueError(f"Invalid instruction: {line!r}")
        add, subtract, comparison, threshold = match.groups()
        instructions.append(
            (1, int(add), comparison, int(threshold) if threshold is not None else None)
            if add is not None
            else (-1, int(subtract), comparison, int(threshold) if threshold is not None else None)
        )
    return instructions


def run_program(text: str, acc: int = 2026) -> int:
    for multiplier, offset, comparison, threshold in parse_program(text):
        if comparison is not None:
            if comparison == "<" and acc >= threshold:
                continue
            if comparison == ">" and acc <= threshold:
                continue
        acc = multiplier * acc + offset
    return acc


def merge_intervals(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    merged = []
    for low, high in sorted(intervals):
        if merged and low <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], high))
        else:
            merged.append((low, high))
    return merged


def possible_inputs(text: str, target: int = 2026) -> list[tuple[int, int]]:
    intervals = [(target, target)]
    for multiplier, offset, comparison, threshold in reversed(parse_program(text)):
        predecessors = []
        for low, high in intervals:
            # If the condition is false, this instruction leaves the value alone.
            if comparison == "<":
                skip_low, skip_high = max(low, threshold), high
            elif comparison == ">":
                skip_low, skip_high = low, min(high, threshold)
            else:
                skip_low, skip_high = 1, 0
            if skip_low <= skip_high:
                predecessors.append((skip_low, skip_high))

            # Invert the transformation, then restrict to inputs satisfying the condition.
            if multiplier == 1:
                apply_low, apply_high = low - offset, high - offset
            else:
                apply_low, apply_high = offset - high, offset - low
            if comparison == "<":
                apply_high = min(apply_high, threshold - 1)
            elif comparison == ">":
                apply_low = max(apply_low, threshold + 1)
            if apply_low <= apply_high:
                predecessors.append((apply_low, apply_high))
        intervals = merge_intervals(predecessors)
    return intervals


def count_inputs(text: str, target: int = 2026) -> int:
    return sum(high - low + 1 for low, high in possible_inputs(text, target))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", nargs="?", type=Path, default=DEFAULT_INPUT)
    args = parser.parse_args()
    text = args.input.read_text()
    print("Part 1:", run_program(text))
    print("Part 2:", count_inputs(text))


if __name__ == "__main__":
    main()
