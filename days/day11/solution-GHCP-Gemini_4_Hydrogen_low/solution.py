from pathlib import Path


def parse_line(line: str):
    parts = line.strip().split(" if ")
    instr = parts[0]
    cond = parts[1] if len(parts) > 1 else None

    cond_op = None
    cond_val = None
    if cond:
        tokens = cond.split()
        cond_op = tokens[1]
        cond_val = int(tokens[2])

    rhs = instr.split(" = ")[1]
    if rhs.startswith("acc + "):
        op = "add"
        val = int(rhs[len("acc + "):])
    elif rhs.endswith(" - acc"):
        op = "sub_from"
        val = int(rhs[: -len(" - acc")])
    else:
        raise ValueError(f"Unknown instruction: {line}")

    return op, val, cond_op, cond_val


def run_program(lines: list[str], initial_acc: int) -> int:
    acc = initial_acc
    for line in lines:
        line = line.strip()
        if not line:
            continue
        op, val, cond_op, cond_val = parse_line(line)
        if cond_op == "<" and not (acc < cond_val):
            continue
        if cond_op == ">" and not (acc > cond_val):
            continue

        if op == "add":
            acc = acc + val
        elif op == "sub_from":
            acc = val - acc
    return acc


def solve_part1(lines: list[str]) -> int:
    return run_program(lines, 2026)


def merge_intervals(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    if not intervals:
        return []
    intervals.sort()
    merged = [intervals[0]]
    for lo, hi in intervals[1:]:
        prev_lo, prev_hi = merged[-1]
        if lo <= prev_hi + 1:
            merged[-1] = (prev_lo, max(prev_hi, hi))
        else:
            merged.append((lo, hi))
    return merged


def solve_part2(lines: list[str], target: int = 2026) -> int:
    instrs = []
    for line in lines:
        line = line.strip()
        if line:
            instrs.append(parse_line(line))

    intervals = [(target, target)]
    for op, val, cond_op, cond_val in reversed(instrs):
        next_intervals = []
        for lo, hi in intervals:
            if cond_op is None:
                if op == "add":
                    next_intervals.append((lo - val, hi - val))
                else:
                    next_intervals.append((val - hi, val - lo))
            else:
                # True branch: apply inverse, then intersect with condition
                if op == "add":
                    t_lo, t_hi = lo - val, hi - val
                else:
                    t_lo, t_hi = val - hi, val - lo

                if cond_op == "<":
                    t_hi = min(t_hi, cond_val - 1)
                else:  # ">"
                    t_lo = max(t_lo, cond_val + 1)

                if t_lo <= t_hi:
                    next_intervals.append((t_lo, t_hi))

                # False branch: identity, then intersect with negated condition
                f_lo, f_hi = lo, hi
                if cond_op == "<":
                    f_lo = max(f_lo, cond_val)
                else:  # ">"
                    f_hi = min(f_hi, cond_val)

                if f_lo <= f_hi:
                    next_intervals.append((f_lo, f_hi))

        intervals = merge_intervals(next_intervals)

    return sum(hi - lo + 1 for lo, hi in intervals)


def main():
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
    ex_res = solve_part1(example)
    assert ex_res == 3545, f"Expected 3545, got {ex_res}"
    ex_res2 = solve_part2(example)
    assert ex_res2 == 40, f"Expected 40, got {ex_res2}"

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day11" / "puzzle_input.txt"
    lines = input_path.read_text().splitlines()
    print("Part 1:", solve_part1(lines))
    print("Part 2:", solve_part2(lines))


if __name__ == "__main__":
    main()
