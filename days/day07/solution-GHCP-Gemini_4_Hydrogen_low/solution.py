import re
from collections import deque
from fractions import Fraction
from pathlib import Path

RE_AT = re.compile(r"^([A-Z]+) is at (-?\d+),(-?\d+)$")
RE_FROM = re.compile(r"^([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)$")
RE_BETWEEN = re.compile(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$")


def parse_instructions(text: str) -> dict[str, tuple]:
    rules: dict[str, tuple] = {}
    for raw_line in text.strip().splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if m := RE_AT.match(line):
            name, x, y = m.group(1), int(m.group(2)), int(m.group(3))
            rules[name] = ("at", x, y)
        elif m := RE_FROM.match(line):
            name, dx, dy, src = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)
            rules[name] = ("from", dx, dy, src)
        elif m := RE_BETWEEN.match(line):
            name, a, b = m.group(1), m.group(2), m.group(3)
            rules[name] = ("between", a, b)
        else:
            raise ValueError(f"Unrecognized instruction: {line}")
    return rules


def solve_part1(text: str, target: str = "SHOVEL") -> tuple[int, int]:
    rules = parse_instructions(text)
    memo: dict[str, tuple[int, int]] = {}

    def resolve(name: str) -> tuple[int, int]:
        if name in memo:
            return memo[name]
        rule = rules[name]
        kind = rule[0]
        if kind == "at":
            res = (rule[1], rule[2])
        elif kind == "from":
            _, dx, dy, src = rule
            sx, sy = resolve(src)
            res = (sx + dx, sy + dy)
        elif kind == "between":
            _, a, b = rule
            ax, ay = resolve(a)
            bx, by = resolve(b)
            assert (ax + bx) % 2 == 0 and (ay + by) % 2 == 0
            res = ((ax + bx) // 2, (ay + by) // 2)
        else:
            raise ValueError(f"Unknown rule kind: {kind}")
        memo[name] = res
        return res

    return resolve(target)


def solve_part2(text: str, target: str = "X") -> tuple[int, int]:
    # Each equation is (coeffs: dict[str, int], rhs_x: int, rhs_y: int)
    equations: list[tuple[dict[str, int], int, int]] = []
    var_to_eqs: dict[str, list[int]] = {}

    def add_eq(coeffs: dict[str, int], rx: int, ry: int) -> None:
        idx = len(equations)
        equations.append((coeffs, rx, ry))
        for v in coeffs:
            var_to_eqs.setdefault(v, []).append(idx)

    for raw_line in text.strip().splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if m := RE_AT.match(line):
            add_eq({m.group(1): 1}, int(m.group(2)), int(m.group(3)))
        elif m := RE_FROM.match(line):
            add_eq({m.group(1): 1, m.group(4): -1}, int(m.group(2)), int(m.group(3)))
        elif m := RE_BETWEEN.match(line):
            a, b, c = m.group(1), m.group(2), m.group(3)
            coeffs: dict[str, int] = {a: 2}
            coeffs[b] = coeffs.get(b, 0) - 1
            coeffs[c] = coeffs.get(c, 0) - 1
            add_eq(coeffs, 0, 0)

    # Find connected component of `target`
    comp_vars: set[str] = {target}
    comp_eqs: set[int] = set()
    q = deque([target])
    while q:
        v = q.popleft()
        for eq_idx in var_to_eqs.get(v, []):
            if eq_idx in comp_eqs:
                continue
            comp_eqs.add(eq_idx)
            for nv in equations[eq_idx][0]:
                if nv not in comp_vars:
                    comp_vars.add(nv)
                    q.append(nv)

    vars_list = sorted(comp_vars)
    var_idx = {v: i for i, v in enumerate(vars_list)}
    n = len(vars_list)
    t_col = var_idx[target]

    # Build augmented matrix with 2 RHS columns (x and y)
    mat: list[list[Fraction]] = []
    for eq_idx in comp_eqs:
        coeffs, rx, ry = equations[eq_idx]
        row = [Fraction(0)] * (n + 2)
        for v, c in coeffs.items():
            row[var_idx[v]] = Fraction(c)
        row[n] = Fraction(rx)
        row[n + 1] = Fraction(ry)
        mat.append(row)

    # Gaussian elimination (RREF)
    pivot_row = 0
    pivot_col_for_row: dict[int, int] = {}
    for col in range(n):
        sel = None
        for r in range(pivot_row, len(mat)):
            if mat[r][col] != 0:
                sel = r
                break
        if sel is None:
            continue
        mat[pivot_row], mat[sel] = mat[sel], mat[pivot_row]
        inv = Fraction(1) / mat[pivot_row][col]
        for c in range(col, n + 2):
            mat[pivot_row][c] *= inv
        for r in range(len(mat)):
            if r != pivot_row and mat[r][col] != 0:
                factor = mat[r][col]
                for c in range(col, n + 2):
                    mat[r][c] -= factor * mat[pivot_row][c]
        pivot_col_for_row[pivot_row] = col
        pivot_row += 1

    for r, col in pivot_col_for_row.items():
        if col == t_col:
            rx, ry = mat[r][n], mat[r][n + 1]
            assert rx.denominator == 1 and ry.denominator == 1
            return int(rx), int(ry)

    raise ValueError(f"Could not solve for {target}")


def main() -> None:
    example = """\
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""
    ex_x, ex_y = solve_part1(example)
    assert (ex_x, ex_y) == (10185, 13797), f"Example failed: {(ex_x, ex_y)}"

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day07" / "puzzle_input.txt"
    text = input_path.read_text()
    x, y = solve_part1(text)
    print(f"Part 1: {x},{y}")
    x2, y2 = solve_part2(text, target="X")
    print(f"Part 2: {x2},{y2}")


if __name__ == "__main__":
    main()
