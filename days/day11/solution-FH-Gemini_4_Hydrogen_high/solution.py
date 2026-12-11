from pathlib import Path
import re

INSTR_RE = re.compile(
    r"^acc = (?:(acc \+ (-?\d+))|((-?\d+) - acc))(?: if acc ([<>]) (-?\d+))?$"
)


def parse_program(text: str):
    program = []
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        m = INSTR_RE.match(line)
        if not m:
            raise ValueError(f"Unrecognized instruction: {line!r}")
        if m.group(1) is not None:
            op = "add"
            x = int(m.group(2))
        else:
            op = "sub_from"
            x = int(m.group(4))
        cond_op = m.group(5)
        cond_val = int(m.group(6)) if cond_op is not None else None
        program.append((op, x, cond_op, cond_val))
    return program


def run_program(program, acc: int) -> int:
    for op, x, cond_op, cond_val in program:
        if cond_op == "<" and not (acc < cond_val):
            continue
        if cond_op == ">" and not (acc > cond_val):
            continue
        if op == "add":
            acc = acc + x
        else:
            acc = x - acc
    return acc


def normalize_intervals(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    if not intervals:
        return []
    intervals = sorted((lo, hi) for lo, hi in intervals if lo <= hi)
    if not intervals:
        return []
    res = [intervals[0]]
    for lo, hi in intervals[1:]:
        if lo <= res[-1][1] + 1:
            if hi > res[-1][1]:
                res[-1] = (res[-1][0], hi)
        else:
            res.append((lo, hi))
    return res


def intersect_intervals(
    intervals: list[tuple[int, int]], a: int, b: int
) -> list[tuple[int, int]]:
    if a > b:
        return []
    res = []
    for lo, hi in intervals:
        nlo = lo if lo > a else a
        nhi = hi if hi < b else b
        if nlo <= nhi:
            res.append((nlo, nhi))
    return res


def compute_preimage(program, target: int) -> list[tuple[int, int]]:
    # Bound larger than any possible intermediate value when starting from finite target
    bound = abs(target) + sum(
        abs(x) + (abs(cond_val) if cond_val is not None else 0)
        for _, x, _, cond_val in program
    ) + 10**9
    neg_inf = -bound
    pos_inf = bound

    intervals = [(target, target)]
    for op, x, cond_op, cond_val in reversed(program):
        if op == "add":
            inv = [(lo - x, hi - x) for lo, hi in intervals]
        else:
            inv = [(x - hi, x - lo) for lo, hi in reversed(intervals)]

        if cond_op is None:
            intervals = inv
        elif cond_op == "<":
            taken = intersect_intervals(inv, neg_inf, cond_val - 1)
            skipped = intersect_intervals(intervals, cond_val, pos_inf)
            intervals = normalize_intervals(taken + skipped)
        elif cond_op == ">":
            taken = intersect_intervals(inv, cond_val + 1, pos_inf)
            skipped = intersect_intervals(intervals, neg_inf, cond_val)
            intervals = normalize_intervals(taken + skipped)

        for lo, hi in intervals:
            if lo <= neg_inf + 100 or hi >= pos_inf - 100:
                raise RuntimeError("Infinite or out-of-bound preimage encountered")

    return intervals


def solve_part1(text: str, initial_acc: int = 2026) -> int:
    program = parse_program(text)
    return run_program(program, initial_acc)


def solve_part2(text: str, target: int = 2026) -> int:
    program = parse_program(text)
    intervals = compute_preimage(program, target)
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

EXAMPLE_PART2_EXPECTED = [
    412, 415, 416, 421, 422, 423, 424, 429, 430, 433, 438, 441, 442, 447,
    448, 449, 450, 455, 456, 459, 460, 463, 464, 469, 470, 471, 472, 477,
    478, 481, 486, 489, 490, 495, 496, 497, 498, 503, 504, 507,
]


def main():
    ex1 = solve_part1(EXAMPLE, 2026)
    assert ex1 == 3545, f"Example Part 1 failed: expected 3545, got {ex1}"

    ex_prog = parse_program(EXAMPLE)
    ex_iv = compute_preimage(ex_prog, 2026)
    ex_pts = [v for lo, hi in ex_iv for v in range(lo, hi + 1)]
    assert ex_pts == EXAMPLE_PART2_EXPECTED, f"Example Part 2 mismatch: {ex_pts}"
    assert solve_part2(EXAMPLE, 2026) == 40
    print(f"Examples passed: Part 1 = {ex1}, Part 2 = {len(ex_pts)}")

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day11" / "puzzle_input.txt"
    text = input_path.read_text()
    ans1 = solve_part1(text, 2026)
    ans2 = solve_part2(text, 2026)

    # Spot-check boundaries of every 100th interval in the puzzle input
    prog = parse_program(text)
    intervals = compute_preimage(prog, 2026)
    for lo, hi in intervals[::100]:
        assert run_program(prog, lo) == 2026
        assert run_program(prog, hi) == 2026
        assert run_program(prog, (lo + hi) // 2) == 2026
        assert run_program(prog, lo - 1) != 2026
        assert run_program(prog, hi + 1) != 2026
    # Check first and last intervals too
    for lo, hi in (intervals[0], intervals[-1]):
        assert run_program(prog, lo) == 2026
        assert run_program(prog, hi) == 2026
        assert run_program(prog, lo - 1) != 2026
        assert run_program(prog, hi + 1) != 2026

    print(f"Part 1: {ans1}")
    print(f"Part 2: {ans2}")


if __name__ == "__main__":
    main()
