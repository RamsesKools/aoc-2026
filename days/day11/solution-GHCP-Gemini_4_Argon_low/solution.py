from pathlib import Path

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


def parse_program(text: str):
    instructions = []
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        if " if " in line:
            op_part, cond_part = line.split(" if ")
            cond_tokens = cond_part.split()
            assert cond_tokens[0] == "acc"
            cond_op = cond_tokens[1]
            cond_val = int(cond_tokens[2])
            cond = (cond_op, cond_val)
        else:
            op_part = line
            cond = None

        op_tokens = op_part.split()
        assert op_tokens[0] == "acc" and op_tokens[1] == "="
        if op_tokens[2] == "acc" and op_tokens[3] == "+":
            op_type = "add"
            op_val = int(op_tokens[4])
        elif op_tokens[3] == "-" and op_tokens[4] == "acc":
            op_type = "sub"
            op_val = int(op_tokens[2])
        else:
            raise ValueError(f"Unknown instruction: {line}")

        instructions.append((op_type, op_val, cond))
    return instructions


def run_program(instructions, acc: int) -> int:
    for op_type, op_val, cond in instructions:
        if cond is not None:
            cond_op, cond_val = cond
            if cond_op == "<" and not (acc < cond_val):
                continue
            if cond_op == ">" and not (acc > cond_val):
                continue
        if op_type == "add":
            acc = acc + op_val
        elif op_type == "sub":
            acc = op_val - acc
    return acc


def solve_part1(text: str) -> int:
    instructions = parse_program(text)
    return run_program(instructions, 2026)


def merge_intervals(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    if not intervals:
        return []
    intervals = sorted(intervals)
    merged = [intervals[0]]
    for lo, hi in intervals[1:]:
        prev_lo, prev_hi = merged[-1]
        if lo <= prev_hi + 1:
            merged[-1] = (prev_lo, max(prev_hi, hi))
        else:
            merged.append((lo, hi))
    return merged


def restrict_interval(
    lo: int, hi: int, cond_op: str, cond_val: int, must_hold: bool
) -> tuple[int, int] | None:
    if cond_op == "<":
        # condition is x < cond_val (i.e. x <= cond_val - 1)
        if must_hold:
            hi = min(hi, cond_val - 1)
        else:
            lo = max(lo, cond_val)
    elif cond_op == ">":
        # condition is x > cond_val (i.e. x >= cond_val + 1)
        if must_hold:
            lo = max(lo, cond_val + 1)
        else:
            hi = min(hi, cond_val)
    return (lo, hi) if lo <= hi else None


def solve_part2(text: str, target: int = 2026) -> int:
    instructions = parse_program(text)
    intervals = [(target, target)]
    for op_type, op_val, cond in reversed(instructions):
        next_intervals = []
        for lo, hi in intervals:
            if cond is None:
                if op_type == "add":
                    next_intervals.append((lo - op_val, hi - op_val))
                else:
                    next_intervals.append((op_val - hi, op_val - lo))
            else:
                cond_op, cond_val = cond
                # Case 1: condition was False, so x == y
                res_false = restrict_interval(lo, hi, cond_op, cond_val, False)
                if res_false is not None:
                    next_intervals.append(res_false)
                # Case 2: condition was True, so op was applied to x to get y
                if op_type == "add":
                    x_lo, x_hi = lo - op_val, hi - op_val
                else:
                    x_lo, x_hi = op_val - hi, op_val - lo
                res_true = restrict_interval(x_lo, x_hi, cond_op, cond_val, True)
                if res_true is not None:
                    next_intervals.append(res_true)
        intervals = merge_intervals(next_intervals)
    return sum(hi - lo + 1 for lo, hi in intervals)


def main():
    assert solve_part1(EXAMPLE) == 3545
    assert solve_part2(EXAMPLE) == 40
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day11" / "puzzle_input.txt"
    puzzle_input = input_path.read_text()
    print(f"Part 1: {solve_part1(puzzle_input)}")
    print(f"Part 2: {solve_part2(puzzle_input)}")


if __name__ == "__main__":
    main()
