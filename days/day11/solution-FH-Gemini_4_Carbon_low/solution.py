from pathlib import Path
import re

EXAMPLE = """acc = acc + 48 if acc < 460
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
acc = acc + -359"""

EXAMPLE_PART2_IDS = [
    412, 415, 416, 421, 422, 423, 424, 429, 430, 433, 438, 441, 442, 447,
    448, 449, 450, 455, 456, 459, 460, 463, 464, 469, 470, 471, 472, 477,
    478, 481, 486, 489, 490, 495, 496, 497, 498, 503, 504, 507,
]

LINE_RE = re.compile(
    r"^acc = (?:(acc \+ (-?\d+))|((-?\d+) - acc))(?: if acc ([<>]) (-?\d+))?$"
)


def parse_program(text: str):
    instructions = []
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        m = LINE_RE.match(line)
        if not m:
            raise ValueError(f"Cannot parse line: {line!r}")
        if m.group(1) is not None:
            op = "add"
            val = int(m.group(2))
        else:
            op = "sub"
            val = int(m.group(4))
        cond_op = m.group(5)
        cond_val = int(m.group(6)) if cond_op is not None else None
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
        elif op == "sub":
            acc = val - acc
    return acc


def preimage_intervals(instructions, target: int = 2026) -> list[tuple[int, int]]:
    """Compute sorted, disjoint inclusive intervals [lo, hi] of inputs producing target."""
    intervals = [(target, target)]
    for op, val, cond_op, cond_val in reversed(instructions):
        nxt = []
        for lo, hi in intervals:
            if cond_op is None:
                if op == "add":
                    nxt.append((lo - val, hi - val))
                else:
                    nxt.append((val - hi, val - lo))
            elif cond_op == "<":
                # Branch not taken: acc >= cond_val, acc unchanged
                a, b = max(lo, cond_val), hi
                if a <= b:
                    nxt.append((a, b))
                # Branch taken: acc <= cond_val - 1
                if op == "add":
                    a, b = lo - val, min(hi - val, cond_val - 1)
                else:
                    a, b = val - hi, min(val - lo, cond_val - 1)
                if a <= b:
                    nxt.append((a, b))
            elif cond_op == ">":
                # Branch not taken: acc <= cond_val, acc unchanged
                a, b = lo, min(hi, cond_val)
                if a <= b:
                    nxt.append((a, b))
                # Branch taken: acc >= cond_val + 1
                if op == "add":
                    a, b = max(lo - val, cond_val + 1), hi - val
                else:
                    a, b = max(val - hi, cond_val + 1), val - lo
                if a <= b:
                    nxt.append((a, b))
        if not nxt:
            return []
        nxt.sort()
        merged = [nxt[0]]
        for a, b in nxt[1:]:
            if a <= merged[-1][1] + 1:
                if b > merged[-1][1]:
                    merged[-1] = (merged[-1][0], b)
            else:
                merged.append((a, b))
        intervals = merged
    return intervals


def solve_part1(text: str) -> int:
    instructions = parse_program(text)
    return run_program(instructions, 2026)


def solve_part2(text: str) -> int:
    instructions = parse_program(text)
    intervals = preimage_intervals(instructions, 2026)
    return sum(b - a + 1 for a, b in intervals)


if __name__ == "__main__":
    ex_insts = parse_program(EXAMPLE)
    assert run_program(ex_insts, 2026) == 3545
    ex_ivs = preimage_intervals(ex_insts, 2026)
    ex_ids = [x for a, b in ex_ivs for x in range(a, b + 1)]
    assert ex_ids == EXAMPLE_PART2_IDS
    assert solve_part2(EXAMPLE) == 40

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day11" / "puzzle_input.txt"
    puzzle_text = input_path.read_text()
    print(f"Part 1: {solve_part1(puzzle_text)}")
    print(f"Part 2: {solve_part2(puzzle_text)}")
