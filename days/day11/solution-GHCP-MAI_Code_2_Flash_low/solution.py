import re
from pathlib import Path

INSTRUCTION = re.compile(
    r"^acc = (?:(acc [+-] (-?\d+))|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?$"
)


def intersect(a, b):
    al, ar = a
    bl, br = b
    lo = bl if al is None else (al if bl is None else max(al, bl))
    hi = br if ar is None else (ar if br is None else min(ar, br))
    if lo is not None and hi is not None and lo > hi:
        return None
    return lo, hi


def merge_intervals(intervals):
    finite = sorted(((lo, hi) for lo, hi in intervals), key=lambda interval: (-10**100 if interval[0] is None else interval[0]))
    merged = []
    for lo, hi in finite:
        if not merged:
            merged.append([lo, hi])
            continue
        old_lo, old_hi = merged[-1]
        if lo is not None and old_hi is not None and lo > old_hi + 1:
            merged.append([lo, hi])
        else:
            if lo is None:
                new_lo = None
            else:
                new_lo = old_lo
            if old_hi is None or hi is None:
                new_hi = None
            else:
                new_hi = max(old_hi, hi)
            merged[-1] = [new_lo, new_hi]
    return [(lo, hi) for lo, hi in merged]


def count_solutions(lines: list[str], target: int) -> tuple[int, list[int]]:
    intervals = [(target, target)]

    for raw_line in reversed(lines):
        line = raw_line.strip()
        if not line:
            continue
        match = INSTRUCTION.match(line)
        if not match:
            raise ValueError(f"Invalid instruction: {line}")

        add_operand = match.group(2)
        subtract_operand = match.group(3)
        operator = match.group(4)
        threshold = match.group(5)

        next_intervals = []
        for lo, hi in intervals:
            if add_operand is not None:
                increment = int(add_operand)
                true_pre = (None if lo is None else lo - increment,
                            None if hi is None else hi - increment)
                false_pre = (lo, hi)
            else:
                constant = int(subtract_operand)
                true_pre = (None if hi is None else constant - hi,
                            None if lo is None else constant - lo)
                false_pre = (lo, hi)

            if operator:
                threshold_value = int(threshold)
                if operator == "<":
                    true_condition = (None, threshold_value - 1)
                    false_condition = (threshold_value, None)
                else:
                    true_condition = (threshold_value + 1, None)
                    false_condition = (None, threshold_value)

                true_result = intersect(true_pre, true_condition)
                false_result = intersect(false_pre, false_condition)
            else:
                true_result = true_pre
                false_result = None

            if true_result is not None:
                next_intervals.append(true_result)
            if false_result is not None:
                next_intervals.append(false_result)

        intervals = merge_intervals(next_intervals)

    locations = []
    count = 0
    for lo, hi in intervals:
        if lo is None or hi is None:
            raise ValueError("Location IDs are not bounded")
        count += hi - lo + 1
        # Locations are retained only implicitly as intervals.
    return count, []


def main() -> None:
    example = """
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
""".strip().splitlines()

    count, locations = count_solutions(example, 2026)
    assert count == 40

    input_path = Path("inputs/day11/puzzle_input.txt")
    lines = input_path.read_text().splitlines()
    count, locations = count_solutions(lines, 2026)
    print(count)


if __name__ == "__main__":
    main()
