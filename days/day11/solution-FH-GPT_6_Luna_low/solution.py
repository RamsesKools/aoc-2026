import re
from pathlib import Path

LINE = re.compile(r"acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?$")
Interval = tuple[int | None, int | None]


def parse(program: str):
    instructions = []
    for line in program.splitlines():
        line = line.strip()
        if not line:
            continue
        match = LINE.fullmatch(line)
        if not match:
            raise ValueError(f"Invalid instruction: {line}")
        add, constant, operator, threshold = match.groups()
        # operation: add c, or reflect as c - x
        instructions.append(("add", int(add)) if add is not None else ("reflect", int(constant), operator, int(threshold)) if operator else ("reflect", int(constant), None, None))
        if add is not None:
            instructions[-1] = ("add", int(add), operator, int(threshold) if threshold is not None else None)
    return instructions


def run(program: str, initial: int) -> int:
    acc = initial
    for kind, value, operator, threshold in parse(program):
        if operator and not (acc < threshold if operator == "<" else acc > threshold):
            continue
        acc = acc + value if kind == "add" else value - acc
    return acc


def intersect(a: Interval, b: Interval) -> Interval | None:
    lo = b[0] if a[0] is None else a[0] if b[0] is None else max(a[0], b[0])
    hi = b[1] if a[1] is None else a[1] if b[1] is None else min(a[1], b[1])
    return (lo, hi) if lo is None or hi is None or lo <= hi else None


def merge(intervals: list[Interval]) -> list[Interval]:
    intervals.sort(key=lambda i: (i[0] is not None, i[0] or 0))
    out: list[Interval] = []
    for lo, hi in intervals:
        if out and (out[-1][1] is None or lo is None or lo <= out[-1][1] + 1):
            prev_lo, prev_hi = out[-1]
            out[-1] = (prev_lo, None if prev_hi is None or hi is None else max(prev_hi, hi))
        else:
            out.append((lo, hi))
    return out


def preimage(program: str, target: int) -> list[Interval]:
    intervals: list[Interval] = [(target, target)]
    for kind, value, operator, threshold in reversed(parse(program)):
        result: list[Interval] = []
        enabled = (None, threshold - 1) if operator == "<" else (threshold + 1, None) if operator == ">" else (None, None)
        disabled = (threshold, None) if operator == "<" else (None, threshold) if operator == ">" else None
        for interval in intervals:
            # Inputs on which the operation runs, mapped back from output.
            if kind == "add":
                mapped = (None if interval[0] is None else interval[0] - value,
                          None if interval[1] is None else interval[1] - value)
            else:
                mapped = (None if interval[1] is None else value - interval[1],
                          None if interval[0] is None else value - interval[0])
            part = intersect(mapped, enabled)
            if part is not None:
                result.append(part)
            # Inputs outside the condition pass through unchanged.
            if disabled is not None:
                part = intersect(interval, disabled)
                if part is not None:
                    result.append(part)
        intervals = merge(result)
    return intervals


def count(intervals: list[Interval]) -> int:
    if any(lo is None or hi is None for lo, hi in intervals):
        raise ValueError("Preimage is infinite")
    return sum(hi - lo + 1 for lo, hi in intervals)


if __name__ == "__main__":
    puzzle = Path(__file__).parents[3] / "inputs/day11/puzzle_input.txt"
    print(count(preimage(puzzle.read_text(), 2026)))
