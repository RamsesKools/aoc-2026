"""Day 11: execute the warehouse's accumulator instructions."""

from pathlib import Path
import re

INPUT = Path(__file__).resolve().parents[3] / "inputs/day11/puzzle_input.txt"
INSTRUCTION = re.compile(
    r"acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?"
)


def parse(text):
    program = []
    for line in text.splitlines():
        match = INSTRUCTION.fullmatch(line)
        if not match:
            raise ValueError(f"Invalid instruction: {line!r}")
        add, subtract, comparison, threshold = match.groups()
        program.append((int(add) if add is not None else int(subtract),
                        add is not None, comparison,
                        int(threshold) if threshold is not None else None))
    return program


def run(program, acc):
    for value, is_add, comparison, threshold in program:
        if comparison == "<" and not acc < threshold:
            continue
        if comparison == ">" and not acc > threshold:
            continue
        acc = acc + value if is_add else value - acc
    return acc


def predecessors(program, target):
    """Return disjoint inclusive intervals of inputs producing target."""
    intervals = [(target, target)]
    for value, is_add, comparison, threshold in reversed(program):
        previous = []
        for low, high in intervals:
            # The instruction may have been skipped.
            if comparison == '<':
                if high >= threshold:
                    previous.append((max(low, threshold), high))
            elif comparison == '>':
                if low <= threshold:
                    previous.append((low, min(high, threshold)))

            # Reverse the instruction, then check its condition on the input.
            if is_add:
                left, right = low - value, high - value
            else:
                left, right = value - high, value - low
            if comparison == '<':
                right = min(right, threshold - 1)
            elif comparison == '>':
                left = max(left, threshold + 1)
            if left <= right:
                previous.append((left, right))

        intervals = []
        for left, right in sorted(previous):
            if intervals and left <= intervals[-1][1] + 1:
                intervals[-1] = (intervals[-1][0], max(intervals[-1][1], right))
            else:
                intervals.append((left, right))
    return intervals


def main():
    program = parse(INPUT.read_text())
    print(f"Part 1: {run(program, 2026)}")
    intervals = predecessors(program, 2026)
    print(f"Part 2: {sum(high - low + 1 for low, high in intervals)}")


if __name__ == "__main__":
    main()
