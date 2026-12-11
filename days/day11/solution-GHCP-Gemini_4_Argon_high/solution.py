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


def parse_instructions(text: str):
    instructions = []
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        if " if " in line:
            op_part, cond_part = line.split(" if ")
            if " < " in cond_part:
                cond_op = "<"
                cond_val = int(cond_part.split(" < ")[1])
            elif " > " in cond_part:
                cond_op = ">"
                cond_val = int(cond_part.split(" > ")[1])
            else:
                raise ValueError(f"Unknown condition: {cond_part}")
        else:
            op_part = line
            cond_op = None
            cond_val = None

        if op_part.startswith("acc = acc + "):
            op = "+"
            val = int(op_part[len("acc = acc + ") :])
        elif op_part.endswith(" - acc") and op_part.startswith("acc = "):
            op = "-"
            val = int(op_part[len("acc = ") : -len(" - acc")])
        else:
            raise ValueError(f"Unknown operation: {op_part}")

        instructions.append((op, val, cond_op, cond_val))
    return instructions


def run_program(instructions, acc: int) -> int:
    for op, val, cond_op, cond_val in instructions:
        if cond_op == "<" and not (acc < cond_val):
            continue
        if cond_op == ">" and not (acc > cond_val):
            continue
        if op == "+":
            acc = acc + val
        elif op == "-":
            acc = val - acc
    return acc


def solve_part1(text: str) -> int:
    instructions = parse_instructions(text)
    return run_program(instructions, 2026)


def solve_part2(text: str, target: int = 2026) -> int:
    instructions = parse_instructions(text)
    intervals = [(target, target)]
    for op, val, cond_op, cond_val in reversed(instructions):
        new_intervals = []
        for a, b in intervals:
            if cond_op == "<":
                na, nb = max(a, cond_val), b
                if na <= nb:
                    new_intervals.append((na, nb))
            elif cond_op == ">":
                na, nb = a, min(b, cond_val)
                if na <= nb:
                    new_intervals.append((na, nb))

            if op == "+":
                a2, b2 = a - val, b - val
            else:
                a2, b2 = val - b, val - a

            if cond_op == "<":
                b2 = min(b2, cond_val - 1)
            elif cond_op == ">":
                a2 = max(a2, cond_val + 1)

            if a2 <= b2:
                new_intervals.append((a2, b2))

        new_intervals.sort()
        merged = []
        for a, b in new_intervals:
            if merged and a <= merged[-1][1] + 1:
                merged[-1] = (merged[-1][0], max(merged[-1][1], b))
            else:
                merged.append((a, b))
        intervals = merged

    return sum(b - a + 1 for a, b in intervals)


if __name__ == "__main__":
    assert solve_part1(EXAMPLE) == 3545, f"Expected 3545, got {solve_part1(EXAMPLE)}"
    assert solve_part2(EXAMPLE) == 40, f"Expected 40, got {solve_part2(EXAMPLE)}"
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day11" / "puzzle_input.txt"
    puzzle_text = input_path.read_text()
    ans1 = solve_part1(puzzle_text)
    ans2 = solve_part2(puzzle_text)
    print(f"Part 1: {ans1}")
    print(f"Part 2: {ans2}")
