from pathlib import Path
import re
import sys


INSTRUCTION = re.compile(
    r"acc = (?:(?:acc \+ (-?\d+))|(-?\d+) - acc)"
    r"(?: if acc ([<>]) (-?\d+))?"
)


def run(program: str, initial: int = 2026) -> int:
    acc = initial
    for line in program.splitlines():
        line = line.strip()
        if not line:
            continue

        match = INSTRUCTION.fullmatch(line)
        if match is None:
            raise ValueError(f"Invalid instruction: {line!r}")
        addition, constant, operator, threshold = match.groups()

        if operator == "<" and not acc < int(threshold):
            continue
        if operator == ">" and not acc > int(threshold):
            continue

        if addition is not None:
            acc += int(addition)
        else:
            acc = int(constant) - acc
    return acc


def preimage_count(program: str, target: int = 2026) -> int:
    # Closed integer intervals describe all accumulator values that can still
    # reach the target after the instructions processed so far.
    intervals = [(target, target)]
    instructions = []
    for line in program.splitlines():
        line = line.strip()
        if not line:
            continue
        match = INSTRUCTION.fullmatch(line)
        if match is None:
            raise ValueError(f"Invalid instruction: {line!r}")
        addition, constant, operator, threshold = match.groups()
        instructions.append(
            (
                int(addition) if addition is not None else None,
                int(constant) if constant is not None else None,
                operator,
                int(threshold) if threshold is not None else None,
            )
        )

    for addition, constant, operator, threshold in reversed(instructions):
        candidates = []
        for lo, hi in intervals:
            if operator is None:
                skip_lo, skip_hi = 1, 0
            elif operator == "<":
                skip_lo, skip_hi = max(lo, threshold), hi
            else:

            # A skipped conditional instruction leaves acc unchanged.
                skip_lo, skip_hi = lo, min(hi, threshold)
            if skip_lo <= skip_hi:
                candidates.append((skip_lo, skip_hi))

            # Invert the instruction's transformation on the execute domain.
            if addition is not None:
                in_lo, in_hi = lo - addition, hi - addition
            else:
                in_lo, in_hi = constant - hi, constant - lo

            # The condition is on the value before the instruction.
            if operator == "<":
                in_hi = min(in_hi, threshold - 1)
            elif operator == ">":
                in_lo = max(in_lo, threshold + 1)
            if in_lo <= in_hi:
                candidates.append((in_lo, in_hi))

        candidates.sort()
        intervals = []
        for lo, hi in candidates:
            if intervals and lo <= intervals[-1][1] + 1:
                intervals[-1] = (intervals[-1][0], max(intervals[-1][1], hi))
            else:
                intervals.append((lo, hi))
    return sum(hi - lo + 1 for lo, hi in intervals)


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


def main() -> None:
    assert run(EXAMPLE) == 3545
    assert preimage_count(EXAMPLE) == 40
    if len(sys.argv) > 1:
        program = Path(sys.argv[1]).read_text()
    else:
        program = Path(__file__).parents[3] / "inputs/day11/puzzle_input.txt"
        program = program.read_text()
    print(f"Part One: {run(program)}")
    print(f"Part Two: {preimage_count(program)}")


if __name__ == "__main__":
    main()
