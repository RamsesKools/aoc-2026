from __future__ import annotations

from fractions import Fraction
from pathlib import Path
import re

AT_RE = re.compile(r"^([A-Z]+) is at (-?\d+),(-?\d+)$")
FROM_RE = re.compile(r"^([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)$")
BETWEEN_RE = re.compile(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$")

EXAMPLE_INPUT = """\
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""


def parse_instructions(text: str) -> list[tuple]:
    rules = []
    for raw_line in text.strip().splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if m := AT_RE.match(line):
            rules.append(("at", m.group(1), Fraction(int(m.group(2))), Fraction(int(m.group(3)))))
        elif m := FROM_RE.match(line):
            rules.append(("from", m.group(1), Fraction(int(m.group(2))), Fraction(int(m.group(3))), m.group(4)))
        elif m := BETWEEN_RE.match(line):
            rules.append(("between", m.group(1), m.group(2), m.group(3)))
        else:
            raise ValueError(f"Unrecognized instruction: {line}")
    return rules


def solve_sparse_linear(eqs: list[tuple[dict[int, Fraction], Fraction]]) -> dict[int, Fraction]:
    """Solve a potentially underdetermined sparse linear system over Q, returning uniquely determined variables."""
    rows: list[list] = []
    for coeffs, rhs in eqs:
        clean = {col: val for col, val in coeffs.items() if val != 0}
        if clean or rhs != 0:
            rows.append([clean, Fraction(rhs)])

    pivots: dict[int, int] = {}  # pivot_col -> row_index
    for r_idx in range(len(rows)):
        d, rhs = rows[r_idx]
        # Eliminate already-pivoted columns from this row
        for p_col in list(d.keys()):
            if p_col in pivots:
                factor = d.pop(p_col)
                p_d, p_rhs = rows[pivots[p_col]]
                for k, v in p_d.items():
                    if k != p_col:
                        nv = d.get(k, Fraction(0)) - factor * v
                        if nv == 0:
                            d.pop(k, None)
                        else:
                            d[k] = nv
                rhs -= factor * p_rhs
        rows[r_idx][1] = rhs

        if not d:
            if rhs != 0:
                raise ValueError("Inconsistent system of location instructions")
            continue

        p_col = min(d.keys())
        pv = d[p_col]
        for k in list(d.keys()):
            d[k] /= pv
        rhs /= pv
        rows[r_idx][1] = rhs

        # Eliminate p_col from all previous pivot rows (Gauss-Jordan RREF)
        for prev_r in pivots.values():
            prev_d, prev_rhs = rows[prev_r]
            if p_col in prev_d:
                factor = prev_d.pop(p_col)
                for k, v in d.items():
                    if k != p_col:
                        nv = prev_d.get(k, Fraction(0)) - factor * v
                        if nv == 0:
                            prev_d.pop(k, None)
                        else:
                            prev_d[k] = nv
                rows[prev_r][1] -= factor * rhs

        pivots[p_col] = r_idx

    determined: dict[int, Fraction] = {}
    for col, r_idx in pivots.items():
        if len(rows[r_idx][0]) == 1:
            determined[col] = rows[r_idx][1]
    return determined


def solve_locations(rules: list[tuple]) -> dict[str, tuple[Fraction, Fraction]]:
    nodes_set: set[str] = set()
    for rule in rules:
        if rule[0] == "at":
            nodes_set.add(rule[1])
        elif rule[0] == "from":
            nodes_set.update((rule[1], rule[4]))
        elif rule[0] == "between":
            nodes_set.update((rule[1], rule[2], rule[3]))

    nodes = sorted(nodes_set)
    idx = {name: i for i, name in enumerate(nodes)}

    # Since X and Y coordinates obey identical linear coefficients with only different RHS constants,
    # we can solve both coordinates simultaneously or independently.
    eqs_x: list[tuple[dict[int, Fraction], Fraction]] = []
    eqs_y: list[tuple[dict[int, Fraction], Fraction]] = []

    for rule in rules:
        kind = rule[0]
        if kind == "at":
            _, loc, cx, cy = rule
            eqs_x.append(({idx[loc]: Fraction(1)}, cx))
            eqs_y.append(({idx[loc]: Fraction(1)}, cy))
        elif kind == "from":
            _, dst, dx, dy, src = rule
            coeffs: dict[int, Fraction] = {}
            coeffs[idx[dst]] = coeffs.get(idx[dst], Fraction(0)) + 1
            coeffs[idx[src]] = coeffs.get(idx[src], Fraction(0)) - 1
            eqs_x.append((dict(coeffs), dx))
            eqs_y.append((dict(coeffs), dy))
        elif kind == "between":
            _, mid, a, b = rule
            coeffs = {}
            coeffs[idx[mid]] = coeffs.get(idx[mid], Fraction(0)) + 2
            coeffs[idx[a]] = coeffs.get(idx[a], Fraction(0)) - 1
            coeffs[idx[b]] = coeffs.get(idx[b], Fraction(0)) - 1
            eqs_x.append((dict(coeffs), Fraction(0)))
            eqs_y.append((dict(coeffs), Fraction(0)))

    det_x = solve_sparse_linear(eqs_x)
    det_y = solve_sparse_linear(eqs_y)

    known: dict[str, tuple[Fraction, Fraction]] = {}
    for name, i in idx.items():
        if i in det_x and i in det_y:
            known[name] = (det_x[i], det_y[i])
    return known


def format_coord(pt: tuple[Fraction, Fraction]) -> str:
    x, y = pt
    assert x.denominator == 1 and y.denominator == 1, f"Non-integer coordinate: {pt}"
    return f"{x.numerator},{y.numerator}"


def solve_part1(text: str) -> str:
    known = solve_locations(parse_instructions(text))
    return format_coord(known["SHOVEL"])


def solve_part2(text: str) -> str:
    known = solve_locations(parse_instructions(text))
    return format_coord(known["X"])


def _run_tests() -> None:
    assert solve_part1(EXAMPLE_INPUT) == "10185,13797"

    # Test simultaneous linear cycle (triangle of midpoints + unrelated underdetermined component)
    cycle_test = """\
MAB is at 3,5
MBC is at 5,8
MCA is at 4,3
MAB is between A and B
MBC is between B and C
MCA is between C and A
X is +10,-2 from A
UNKA is between UNKB and UNKC
"""
    # A=(2,0), B=(4,10), C=(6,6) -> MAB=(3,5), MBC=(5,8), MCA=(4,3); X=(12,-2)
    assert solve_part2(cycle_test) == "12,-2"


def main() -> None:
    _run_tests()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day07" / "puzzle_input.txt"
    puzzle_text = input_path.read_text()
    known = solve_locations(parse_instructions(puzzle_text))
    print(f"Part 1: {format_coord(known['SHOVEL'])}")
    print(f"Part 2: {format_coord(known['X'])}")


if __name__ == "__main__":
    main()
