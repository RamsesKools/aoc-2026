import re
from collections import defaultdict, deque
from fractions import Fraction
from pathlib import Path


def parse_instructions(text: str) -> list[tuple]:
    instructions = []
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        if m := re.fullmatch(r"([A-Z]+) is at (-?\d+),(-?\d+)", line):
            instructions.append(("at", m.group(1), Fraction(int(m.group(2))), Fraction(int(m.group(3)))))
        elif m := re.fullmatch(r"([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)", line):
            instructions.append(("from", m.group(1), Fraction(int(m.group(2))), Fraction(int(m.group(3))), m.group(4)))
        elif m := re.fullmatch(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)", line):
            instructions.append(("between", m.group(1), m.group(2), m.group(3)))
        else:
            raise ValueError(f"Unrecognized line: {line}")
    return instructions


def solve_target(instructions: list[tuple], target: str) -> str:
    # Build adjacency to find the connected component containing target
    adj: dict[str, set[str]] = defaultdict(set)
    instr_vars: list[tuple[tuple, list[str]]] = []
    for instr in instructions:
        kind = instr[0]
        if kind == "at":
            vs = [instr[1]]
        elif kind == "from":
            vs = [instr[1], instr[4]]
        elif kind == "between":
            vs = [instr[1], instr[2], instr[3]]
        else:
            raise ValueError(f"Unknown kind: {kind}")
        instr_vars.append((instr, vs))
        for u in vs:
            for v in vs:
                if u != v:
                    adj[u].add(v)

    comp = {target}
    q = deque([target])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if v not in comp:
                comp.add(v)
                q.append(v)

    vars_list = sorted(comp)
    var_idx = {v: i for i, v in enumerate(vars_list)}
    n = len(vars_list)

    # Build sparse/dense rows: each row is [c_0, ..., c_{n-1}, rhs_x, rhs_y]
    rows: list[list[Fraction]] = []
    for instr, vs in instr_vars:
        if vs[0] not in comp:
            continue
        row = [Fraction(0)] * (n + 2)
        kind = instr[0]
        if kind == "at":
            _, name, x, y = instr
            row[var_idx[name]] = Fraction(1)
            row[n] = x
            row[n + 1] = y
        elif kind == "from":
            _, y_name, dx, dy, x_name = instr
            row[var_idx[y_name]] += Fraction(1)
            row[var_idx[x_name]] -= Fraction(1)
            row[n] = dx
            row[n + 1] = dy
        elif kind == "between":
            _, z_name, a_name, b_name = instr
            row[var_idx[z_name]] += Fraction(2)
            row[var_idx[a_name]] -= Fraction(1)
            row[var_idx[b_name]] -= Fraction(1)
        rows.append(row)

    # Gaussian elimination to RREF
    pivot_row = 0
    pivot_cols: dict[int, int] = {}
    for col in range(n):
        sel = None
        for r in range(pivot_row, len(rows)):
            if rows[r][col] != 0:
                sel = r
                break
        if sel is None:
            continue
        rows[pivot_row], rows[sel] = rows[sel], rows[pivot_row]
        piv = rows[pivot_row][col]
        if piv != 1:
            rows[pivot_row] = [val / piv for val in rows[pivot_row]]
        for r in range(len(rows)):
            if r != pivot_row and rows[r][col] != 0:
                factor = rows[r][col]
                prow = rows[pivot_row]
                rrow = rows[r]
                for c in range(col, n + 2):
                    if prow[c] != 0:
                        rrow[c] -= factor * prow[c]
        pivot_cols[col] = pivot_row
        pivot_row += 1

    # Verify consistency
    for r in range(pivot_row, len(rows)):
        assert rows[r][n] == 0 and rows[r][n + 1] == 0, f"Inconsistent system at row {r}"

    t_col = var_idx[target]
    assert t_col in pivot_cols, f"Target {target} is not uniquely determined"
    r = pivot_cols[t_col]
    # Check no other non-zero coefficients in target's row
    for c in range(n):
        if c != t_col:
            assert rows[r][c] == 0, f"Target {target} depends on free variable {vars_list[c]}"

    x, y = rows[r][n], rows[r][n + 1]
    assert x.denominator == 1 and y.denominator == 1, f"Non-integer {target}: {x},{y}"
    return f"{x.numerator},{y.numerator}"


EXAMPLE = """
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""


def main() -> None:
    ex_p1 = solve_target(parse_instructions(EXAMPLE), "SHOVEL")
    assert ex_p1 == "10185,13797", f"Example Part 1 failed: {ex_p1}"
    print(f"Example Part 1: {ex_p1}")

    input_path = Path("inputs/day07/puzzle_input.txt")
    instructions = parse_instructions(input_path.read_text())
    p1 = solve_target(instructions, "SHOVEL")
    print(f"Part 1: {p1}")
    p2 = solve_target(instructions, "X")
    print(f"Part 2: {p2}")


if __name__ == "__main__":
    main()
