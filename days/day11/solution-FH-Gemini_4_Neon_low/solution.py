from pathlib import Path


def parse_instructions(text: str):
    instructions = []
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        if " if " in line:
            op_part, cond_part = line.split(" if ")
            cond_parts = cond_part.split()
            assert cond_parts[0] == "acc"
            cond_op = cond_parts[1]
            cond_val = int(cond_parts[2])
        else:
            op_part = line
            cond_op = None
            cond_val = None

        if op_part.startswith("acc = acc + "):
            op = "add"
            val = int(op_part[len("acc = acc + "):])
        elif op_part.startswith("acc = ") and op_part.endswith(" - acc"):
            op = "sub"
            val = int(op_part[len("acc = "):-len(" - acc")])
        else:
            raise ValueError(f"Unknown instruction: {line}")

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
        elif op == "sub":
            acc = val - acc
    return acc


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


def preimage_step(intervals, inst):
    op, val, cond_op, cond_val = inst
    new_intervals = []
    for lo, hi in intervals:
        if op == "add":
            t_lo, t_hi = lo - val, hi - val
        else:  # sub
            t_lo, t_hi = val - hi, val - lo

        if cond_op is None:
            new_intervals.append((t_lo, t_hi))
        elif cond_op == "<":
            # Condition true: x <= cond_val - 1
            if t_lo <= cond_val - 1:
                new_intervals.append((t_lo, min(t_hi, cond_val - 1)))
            # Condition false: x >= cond_val
            if hi >= cond_val:
                new_intervals.append((max(lo, cond_val), hi))
        elif cond_op == ">":
            # Condition true: x >= cond_val + 1
            if t_hi >= cond_val + 1:
                new_intervals.append((max(t_lo, cond_val + 1), t_hi))
            # Condition false: x <= cond_val
            if lo <= cond_val:
                new_intervals.append((lo, min(hi, cond_val)))
    return merge_intervals(new_intervals)


def solve_part2(instructions, target: int = 2026):
    intervals = [(target, target)]
    max_len = 1
    for i, inst in enumerate(reversed(instructions)):
        intervals = preimage_step(intervals, inst)
        if len(intervals) > max_len:
            max_len = len(intervals)
        if len(intervals) > 100000:
            print(f"Stopping early at step {i}/{len(instructions)}, intervals={len(intervals)}")
            return None, max_len
    total = sum(hi - lo + 1 for lo, hi in intervals)
    return total, max_len, intervals


EXAMPLE = """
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
    ex_inst = parse_instructions(EXAMPLE)
    ex_res = run_program(ex_inst, 2026)
    assert ex_res == 3545, f"Expected 3545, got {ex_res}"
    print(f"Example Part 1: {ex_res}")

    ex_p2, ex_max, ex_intervals = solve_part2(ex_inst, 2026)
    assert ex_p2 == 40, f"Expected 40, got {ex_p2}"
    print(f"Example Part 2: {ex_p2} (max intervals: {ex_max})")

    input_path = Path("inputs/day11/puzzle_input.txt")
    instructions = parse_instructions(input_path.read_text())
    p1 = run_program(instructions, 2026)
    print(f"Part 1: {p1}")

    res = solve_part2(instructions, 2026)
    print(f"Part 2: {res[0]} (max intervals: {res[1]})")


if __name__ == "__main__":
    main()
