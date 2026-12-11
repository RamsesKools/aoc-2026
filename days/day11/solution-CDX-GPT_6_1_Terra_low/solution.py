from pathlib import Path
import re


INSTRUCTION = re.compile(
    r"acc = (?:acc \+ (?P<add>-?\d+)|(?P<reverse>-?\d+) - acc)"
    r"(?: if acc (?P<op>[<>]) (?P<limit>-?\d+))?"
)


def run(program: str, acc: int = 2026) -> int:
    for line in program.splitlines():
        match = INSTRUCTION.fullmatch(line)
        if not match:
            raise ValueError(f"Invalid instruction: {line!r}")
        op = match.group("op")
        if op:
            limit = int(match.group("limit"))
            if not (acc < limit if op == "<" else acc > limit):
                continue
        if match.group("add") is not None:
            acc += int(match.group("add"))
        else:
            acc = int(match.group("reverse")) - acc
    return acc


def locations(program: str, target: int = 2026) -> list[tuple[int, int]]:
    """Find inclusive intervals of inputs that yield the target."""
    intervals = [(target, target)]
    for line in reversed(program.splitlines()):
        match = INSTRUCTION.fullmatch(line)
        if not match:
            raise ValueError(f"Invalid instruction: {line!r}")
        op = match.group("op")
        limit = int(match.group("limit")) if op else None
        candidates = []
        for lo, hi in intervals:
            # Inputs for which the instruction executes.
            if match.group("add") is not None:
                amount = int(match.group("add"))
                a, b = lo - amount, hi - amount
            else:
                amount = int(match.group("reverse"))
                a, b = amount - hi, amount - lo
            if op == "<":
                b = min(b, limit - 1)
            elif op == ">":
                a = max(a, limit + 1)
            if a <= b:
                candidates.append((a, b))

            # Inputs for which the condition fails pass through unchanged.
            if op == "<":
                a, b = max(lo, limit), hi
            elif op == ">":
                a, b = lo, min(hi, limit)
            else:
                continue
            if a <= b:
                candidates.append((a, b))

        intervals = []
        for lo, hi in sorted(candidates):
            if intervals and lo <= intervals[-1][1] + 1:
                intervals[-1] = (intervals[-1][0], max(hi, intervals[-1][1]))
            else:
                intervals.append((lo, hi))
    return intervals


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[3]
    program = (root / "inputs/day11/puzzle_input.txt").read_text()
    print("Part 1:", run(program))
    print("Part 2:", sum(hi - lo + 1 for lo, hi in locations(program)))
