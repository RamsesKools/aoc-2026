from pathlib import Path
import re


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


LINE_RE = re.compile(
    r"^acc = (?:(acc \+ (-?\d+))|((-?\d+) - acc))(?: if acc ([<>]) (-?\d+))?$"
)


def parse_program(text: str):
    instructions = []
    for raw_line in text.strip().splitlines():
        line = raw_line.strip()
        if not line:
            continue
        m = LINE_RE.match(line)
        if not m:
            raise ValueError(f"Unrecognized instruction: {line!r}")
        if m.group(1) is not None:
            op = "add"
            val = int(m.group(2))
        else:
            op = "sub_from"
            val = int(m.group(4))
        cond_op = m.group(5)
        cond_val = int(m.group(6)) if m.group(6) is not None else None
        instructions.append((op, val, cond_op, cond_val))
    return instructions


def run_program(instructions, initial_acc: int) -> int:
    acc = initial_acc
    for op, val, cond_op, cond_val in instructions:
        if cond_op == "<" and not (acc < cond_val):
            continue
        if cond_op == ">" and not (acc > cond_val):
            continue
        if op == "add":
            acc = acc + val
        elif op == "sub_from":
            acc = val - acc
        else:
            raise ValueError(f"Unknown op: {op}")
    return acc


def merge_intervals(ivs: list[tuple[int, int]]) -> list[tuple[int, int]]:
    if not ivs:
        return []
    ivs.sort()
    merged = [ivs[0]]
    for lo, hi in ivs[1:]:
        mlo, mhi = merged[-1]
        if lo <= mhi + 1:
            if hi > mhi:
                merged[-1] = (mlo, hi)
        else:
            merged.append((lo, hi))
    return merged


def step_backward_intervals(ivs: list[tuple[int, int]], instr) -> list[tuple[int, int]]:
    op, val, cond_op, cond_val = instr
    nxt = []
    for lo, hi in ivs:
        # Case 1: condition was False, so acc did not change
        if cond_op == "<":
            flo, fhi = max(lo, cond_val), hi
            if flo <= fhi:
                nxt.append((flo, fhi))
        elif cond_op == ">":
            flo, fhi = lo, min(hi, cond_val)
            if flo <= fhi:
                nxt.append((flo, fhi))

        # Case 2: condition was True (or unconditional), so instruction executed
        if op == "add":
            tlo, thi = lo - val, hi - val
        else:
            tlo, thi = val - hi, val - lo

        if cond_op == "<":
            thi = min(thi, cond_val - 1)
        elif cond_op == ">":
            tlo = max(tlo, cond_val + 1)

        if tlo <= thi:
            nxt.append((tlo, thi))

    return merge_intervals(nxt)


def count_preimages(instructions, target: int) -> tuple[int, list[tuple[int, int]]]:
    ivs = [(target, target)]
    for instr in reversed(instructions):
        ivs = step_backward_intervals(ivs, instr)
    total = sum(hi - lo + 1 for lo, hi in ivs)
    return total, ivs


def main():
    ex_prog = parse_program(EXAMPLE)
    ex_p1 = run_program(ex_prog, 2026)
    assert ex_p1 == 3545, f"Expected 3545, got {ex_p1}"
    ex_p2, ex_ivs = count_preimages(ex_prog, 2026)
    assert ex_p2 == 40, f"Expected 40, got {ex_p2}"

    input_path = Path("inputs/day11/puzzle_input.txt")
    prog = parse_program(input_path.read_text())
    part1 = run_program(prog, 2026)
    part2, ivs = count_preimages(prog, 2026)

    # Verify boundary points of sample intervals
    for lo, hi in ivs[::1000]:
        assert run_program(prog, lo) == 2026
        assert run_program(prog, hi) == 2026
        assert run_program(prog, lo - 1) != 2026
        assert run_program(prog, hi + 1) != 2026

    print(f"Part 1: {part1}")
    print(f"Part 2: {part2}")


if __name__ == "__main__":
    main()
