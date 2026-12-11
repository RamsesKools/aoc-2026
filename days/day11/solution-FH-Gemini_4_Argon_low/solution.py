from pathlib import Path


def parse_instructions(text: str):
    instructions = []
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        if " if " in line:
            op_part, cond_part = line.split(" if ")
            _, cmp_op, y_str = cond_part.split()
            cond = (cmp_op, int(y_str))
        else:
            op_part = line
            cond = None

        parts = op_part.split()
        if parts[2] == "acc" and parts[3] == "+":
            op = ("+", int(parts[4]))
        elif parts[3] == "-" and parts[4] == "acc":
            op = ("-", int(parts[2]))
        else:
            raise ValueError(f"Unknown instruction format: {line}")

        instructions.append((op, cond))
    return instructions


def cond_satisfied(val: int, cond) -> bool:
    if cond is None:
        return True
    cmp_op, y = cond
    if cmp_op == "<":
        return val < y
    elif cmp_op == ">":
        return val > y
    raise ValueError(f"Unknown condition: {cond}")


def run_program(instructions, acc: int) -> int:
    for (op_type, x), cond in instructions:
        if cond_satisfied(acc, cond):
            if op_type == "+":
                acc = acc + x
            else:
                acc = x - acc
    return acc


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


def filter_cond(intervals: list[tuple[int, int]], cond, satisfy: bool) -> list[tuple[int, int]]:
    if cond is None:
        return intervals if satisfy else []
    cmp_op, y = cond
    # Determine allowed range [min_v, max_v] (using None for +-infinity)
    if (cmp_op == "<" and satisfy) or (cmp_op == ">" and not satisfy):
        # "<" satisfied: val <= y - 1
        # ">" not satisfied: val <= y
        upper = y - 1 if cmp_op == "<" else y
        res = []
        for lo, hi in intervals:
            if lo <= upper:
                res.append((lo, min(hi, upper)))
        return res
    else:
        # ">" satisfied: val >= y + 1
        # "<" not satisfied: val >= y
        lower = y + 1 if cmp_op == ">" else y
        res = []
        for lo, hi in intervals:
            if hi >= lower:
                res.append((max(lo, lower), hi))
        return res


def find_preimage_intervals(instructions, target: int) -> list[tuple[int, int]]:
    intervals = [(target, target)]
    for (op_type, x), cond in reversed(instructions):
        # Branch 1: instruction did not execute -> v_before = v_after, and cond not satisfied on v_before
        not_exec = filter_cond(intervals, cond, satisfy=False)

        # Branch 2: instruction executed -> transform intervals backward, then filter by cond satisfied on v_before
        if op_type == "+":
            # v_before = v_after - x
            transformed = [(lo - x, hi - x) for lo, hi in intervals]
        else:
            # v_before = x - v_after
            transformed = [(x - hi, x - lo) for lo, hi in intervals]
        exec_branch = filter_cond(transformed, cond, satisfy=True)

        intervals = merge_intervals(not_exec + exec_branch)
    return intervals


def count_intervals(intervals: list[tuple[int, int]]) -> int:
    return sum(hi - lo + 1 for lo, hi in intervals)


def test_example():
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
"""
    insts = parse_instructions(example)
    res1 = run_program(insts, 2026)
    assert res1 == 3545, f"Expected 3545, got {res1}"

    intervals = find_preimage_intervals(insts, 2026)
    preimages = [v for lo, hi in intervals for v in range(lo, hi + 1)]
    expected_list = [
        412, 415, 416, 421, 422, 423, 424, 429, 430, 433, 438, 441, 442, 447,
        448, 449, 450, 455, 456, 459, 460, 463, 464, 469, 470, 471, 472, 477,
        478, 481, 486, 489, 490, 495, 496, 497, 498, 503, 504, 507
    ]
    assert preimages == expected_list, f"Mismatch: {preimages}"
    assert count_intervals(intervals) == 40


def main():
    test_example()
    input_path = Path("inputs/day11/puzzle_input.txt")
    text = input_path.read_text()
    insts = parse_instructions(text)
    part1 = run_program(insts, 2026)
    print(f"Part 1: {part1}")
    intervals = find_preimage_intervals(insts, 2026)
    print(f"Number of intervals: {len(intervals)}")
    for lo, hi in intervals[:10]:
        assert run_program(insts, lo) == 2026
        assert run_program(insts, hi) == 2026
        assert run_program(insts, lo - 1) != 2026
        assert run_program(insts, hi + 1) != 2026
    part2 = count_intervals(intervals)
    print(f"Part 2: {part2}")


if __name__ == "__main__":
    main()
