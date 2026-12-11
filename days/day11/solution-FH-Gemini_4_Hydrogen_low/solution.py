from pathlib import Path
import re

INSTR_RE = re.compile(
    r"^acc = (?:(acc) \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?$"
)
INF = 10**30


def parse_program(text: str):
    program = []
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        m = INSTR_RE.match(line)
        if not m:
            raise ValueError(f"Unrecognized instruction: {line}")
        if m.group(1) == "acc":
            op = ("add", int(m.group(2)))
        else:
            op = ("sub_from", int(m.group(3)))
        cond = None
        if m.group(4) is not None:
            cond = (m.group(4), int(m.group(5)))
        program.append((op, cond))
    return program


def run_program(program, acc: int) -> int:
    for (op_type, x), cond in program:
        if cond is not None:
            cmp_op, y = cond
            if cmp_op == "<" and not (acc < y):
                continue
            if cmp_op == ">" and not (acc > y):
                continue
        if op_type == "add":
            acc = acc + x
        else:
            acc = x - acc
    return acc


def merge_intervals(intervals):
    if not intervals:
        return []
    intervals.sort()
    merged = [intervals[0]]
    for lo, hi in intervals[1:]:
        if lo <= merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], max(merged[-1][1], hi))
        else:
            merged.append((lo, hi))
    return merged


def intersect_intervals(intervals, bound_lo: int, bound_hi: int):
    res = []
    for lo, hi in intervals:
        nlo = max(lo, bound_lo)
        nhi = min(hi, bound_hi)
        if nlo <= nhi:
            res.append((nlo, nhi))
    return res


def preimage_op(intervals, op):
    op_type, x = op
    if op_type == "add":
        return [(lo - x, hi - x) for lo, hi in intervals]
    return [(x - hi, x - lo) for lo, hi in intervals]


def count_solutions(program, target: int) -> int:
    intervals = [(target, target)]
    for op, cond in reversed(program):
        if cond is None:
            intervals = preimage_op(intervals, op)
        else:
            cmp_op, y = cond
            if cmp_op == "<":
                branch_true = intersect_intervals(preimage_op(intervals, op), -INF, y - 1)
                branch_false = intersect_intervals(intervals, y, INF)
            else:
                branch_true = intersect_intervals(preimage_op(intervals, op), y + 1, INF)
                branch_false = intersect_intervals(intervals, -INF, y)
            intervals = merge_intervals(branch_true + branch_false)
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
"""
    ex_prog = parse_program(example)
    assert run_program(ex_prog, 2026) == 3545
    assert count_solutions(ex_prog, 2026) == 40

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day11" / "puzzle_input.txt"
    program = parse_program(input_path.read_text())
    print(f"Part 1: {run_program(program, 2026)}")
    print(f"Part 2: {count_solutions(program, 2026)}")


if __name__ == "__main__":
    main()
