from pathlib import Path
import re

INSTR_RE = re.compile(
    r"^acc = (?:(acc \+ (-?\d+))|((-?\d+) - acc))(?: if acc ([<>]) (-?\d+))?$"
)


def parse_instructions(text: str):
    instructions = []
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        m = INSTR_RE.match(line)
        if not m:
            raise ValueError(f"Unrecognized instruction: {line}")
        if m.group(1) is not None:
            op = "add"
            val = int(m.group(2))
        else:
            op = "sub"
            val = int(m.group(4))
        cond_op = m.group(5)
        cond_val = int(m.group(6)) if m.group(6) is not None else None
        instructions.append((op, val, cond_op, cond_val))
    return instructions


def run_program(instructions, acc: int) -> int:
    for op, val, cond_op, cond_val in instructions:
        if cond_op == "<" and not (acc < cond_val):
            continue
        if cond_op == ">" and not (acc > cond_val):
            continue
        if op == "add":
            acc = acc + val
        else:
            acc = val - acc
    return acc


def solve_part1(text: str, start: int = 2026) -> int:
    instructions = parse_instructions(text)
    return run_program(instructions, start)


def merge_intervals(intervals):
    if not intervals:
        return []
    intervals.sort()
    merged = [intervals[0]]
    for lo, hi in intervals[1:]:
        prev_lo, prev_hi = merged[-1]
        if lo <= prev_hi + 1:
            if hi > prev_hi:
                merged[-1] = (prev_lo, hi)
        else:
            merged.append((lo, hi))
    return merged


def solve_part2(text: str, target: int = 2026) -> int:
    instructions = parse_instructions(text)
    intervals = [(target, target)]

    for op, val, cond_op, cond_val in reversed(instructions):
        next_intervals = []
        for lo, hi in intervals:
            if cond_op is None:
                if op == "add":
                    next_intervals.append((lo - val, hi - val))
                else:
                    next_intervals.append((val - hi, val - lo))
            else:
                # Branch where condition is True
                if op == "add":
                    t_lo, t_hi = lo - val, hi - val
                else:
                    t_lo, t_hi = val - hi, val - lo

                if cond_op == "<":
                    # acc_before <= cond_val - 1
                    t_hi = min(t_hi, cond_val - 1)
                    if t_lo <= t_hi:
                        next_intervals.append((t_lo, t_hi))
                    # Branch where condition is False: acc_before >= cond_val
                    f_lo = max(lo, cond_val)
                    if f_lo <= hi:
                        next_intervals.append((f_lo, hi))
                else:  # cond_op == ">"
                    # acc_before >= cond_val + 1
                    t_lo = max(t_lo, cond_val + 1)
                    if t_lo <= t_hi:
                        next_intervals.append((t_lo, t_hi))
                    # Branch where condition is False: acc_before <= cond_val
                    f_hi = min(hi, cond_val)
                    if lo <= f_hi:
                        next_intervals.append((lo, f_hi))

        intervals = merge_intervals(next_intervals)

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


def main():
    assert solve_part1(EXAMPLE, 2026) == 3545, f"Got {solve_part1(EXAMPLE, 2026)}"
    assert solve_part2(EXAMPLE, 2026) == 40, f"Got {solve_part2(EXAMPLE, 2026)}"

    input_path = Path("inputs/day11/puzzle_input.txt")
    text = input_path.read_text()
    print(f"Part 1: {solve_part1(text, 2026)}")
    print(f"Part 2: {solve_part2(text, 2026)}")


if __name__ == "__main__":
    main()
