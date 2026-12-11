import re
from pathlib import Path


INSTRUCTION = re.compile(
    r"acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?"
)


def run(program: str, acc: int = 2026) -> int:
    for line in program.splitlines():
        match = INSTRUCTION.fullmatch(line.strip())
        if not match:
            raise ValueError(f"Invalid instruction: {line!r}")
        add, subtract, comparison, threshold = match.groups()
        if comparison:
            limit = int(threshold)
            if not (acc < limit if comparison == '<' else acc > limit):
                continue
        acc = acc + int(add) if add is not None else int(subtract) - acc
    return acc


def preimages(program: str, target: int = 2026) -> list[tuple[int, int]]:
    intervals = [(target, target)]
    for line in reversed(program.splitlines()):
        match = INSTRUCTION.fullmatch(line.strip())
        if not match:
            raise ValueError(f"Invalid instruction: {line!r}")
        add, subtract, comparison, threshold = match.groups()
        limit = int(threshold) if comparison else None
        result = []
        for lo, hi in intervals:
            # Invert the arithmetic, then keep only inputs satisfying the condition.
            if add is not None:
                left, right = lo - int(add), hi - int(add)
            else:
                left, right = int(subtract) - hi, int(subtract) - lo
            if comparison == '<':
                right = min(right, limit - 1)
            elif comparison == '>':
                left = max(left, limit + 1)
            if left <= right:
                result.append((left, right))
            # Values failing the condition pass through unchanged.
            if comparison == '<':
                left, right = max(lo, limit), hi
            elif comparison == '>':
                left, right = lo, min(hi, limit)
            else:
                continue
            if left <= right:
                result.append((left, right))
        intervals = []
        for lo, hi in sorted(result):
            if intervals and lo <= intervals[-1][1] + 1:
                intervals[-1] = (intervals[-1][0], max(intervals[-1][1], hi))
            else:
                intervals.append((lo, hi))
    return intervals


if __name__ == '__main__':
    path = Path('inputs/day11/puzzle_input.txt')
    program = path.read_text()
    print('Part 1:', run(program))
    print('Part 2:', sum(hi - lo + 1 for lo, hi in preimages(program)))
