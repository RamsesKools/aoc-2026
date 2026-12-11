from __future__ import annotations

import re
from fractions import Fraction
from pathlib import Path

EXAMPLE_PART1 = """\
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""

EXAMPLE_UNCERTAINTY = """\
A is at 100,200
M is between U and X
M is between U and B
B is +10,-20 from A
"""

RE_AT = re.compile(r"^([A-Z]+) is at (-?\d+),(-?\d+)$")
RE_FROM = re.compile(r"^([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)$")
RE_BETWEEN = re.compile(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$")


def parse_equations(text: str) -> tuple[list[str], list[tuple[dict[int, Fraction], Fraction, Fraction]]]:
    raw_eqs: list[tuple] = []
    names_set: set[str] = set()

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if m := RE_AT.match(line):
            u, x, y = m.group(1), int(m.group(2)), int(m.group(3))
            raw_eqs.append(("at", u, x, y))
            names_set.add(u)
        elif m := RE_FROM.match(line):
            u, dx, dy, v = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)
            raw_eqs.append(("from", u, dx, dy, v))
            names_set.update((u, v))
        elif m := RE_BETWEEN.match(line):
            u, v, w = m.group(1), m.group(2), m.group(3)
            raw_eqs.append(("between", u, v, w))
            names_set.update((u, v, w))
        else:
            raise ValueError(f"Unrecognized instruction: {line}")

    names = sorted(names_set)
    idx = {name: i for i, name in enumerate(names)}
    rows: list[tuple[dict[int, Fraction], Fraction, Fraction]] = []

    for eq in raw_eqs:
        kind = eq[0]
        if kind == "at":
            _, u, x, y = eq
            rows.append(({idx[u]: Fraction(1)}, Fraction(x), Fraction(y)))
        elif kind == "from":
            _, u, dx, dy, v = eq
            coeffs: dict[int, Fraction] = {}
            coeffs[idx[u]] = coeffs.get(idx[u], Fraction(0)) + 1
            coeffs[idx[v]] = coeffs.get(idx[v], Fraction(0)) - 1
            coeffs = {k: val for k, val in coeffs.items() if val != 0}
            rows.append((coeffs, Fraction(dx), Fraction(dy)))
        elif kind == "between":
            _, u, v, w = eq
            coeffs = {}
            coeffs[idx[u]] = coeffs.get(idx[u], Fraction(0)) + 2
            coeffs[idx[v]] = coeffs.get(idx[v], Fraction(0)) - 1
            coeffs[idx[w]] = coeffs.get(idx[w], Fraction(0)) - 1
            coeffs = {k: val for k, val in coeffs.items() if val != 0}
            rows.append((coeffs, Fraction(0), Fraction(0)))

    return names, rows


def solve_determined_locations(text: str) -> dict[str, tuple[Fraction, Fraction]]:
    names, rows = parse_equations(text)
    pivots: dict[int, tuple[dict[int, Fraction], Fraction, Fraction]] = {}

    for coeffs, rx, ry in rows:
        d = dict(coeffs)
        # Eliminate all existing pivot variables appearing in this equation
        for pc in list(d.keys()):
            if pc in pivots:
                factor = d.pop(pc)
                pd, prx, pry = pivots[pc]
                for k, pv in pd.items():
                    if k == pc:
                        continue
                    nv = d.get(k, Fraction(0)) - factor * pv
                    if nv == 0:
                        d.pop(k, None)
                    else:
                        d[k] = nv
                rx -= factor * prx
                ry -= factor * pry

        if not d:
            if rx != 0 or ry != 0:
                raise ValueError("Inconsistent system of location instructions")
            continue

        pivot_col = min(d.keys())
        inv = Fraction(1) / d[pivot_col]
        d = {k: val * inv for k, val in d.items()}
        rx *= inv
        ry *= inv

        # Back-substitute into all existing pivot rows to maintain RREF
        for pc, (pd, prx, pry) in list(pivots.items()):
            if pivot_col in pd:
                factor = pd.pop(pivot_col)
                for k, val in d.items():
                    if k == pivot_col:
                        continue
                    nv = pd.get(k, Fraction(0)) - factor * val
                    if nv == 0:
                        pd.pop(k, None)
                    else:
                        pd[k] = nv
                prx -= factor * rx
                pry -= factor * ry
                pivots[pc] = (pd, prx, pry)

        pivots[pivot_col] = (d, rx, ry)

    determined: dict[str, tuple[Fraction, Fraction]] = {}
    for pc, (pd, rx, ry) in pivots.items():
        if len(pd) == 1:
            determined[names[pc]] = (rx, ry)
    return determined


def format_coords(coords: tuple[Fraction, Fraction]) -> str:
    x, y = coords
    if x.denominator != 1 or y.denominator != 1:
        raise ValueError(f"Expected integer coordinates, got {x},{y}")
    return f"{x.numerator},{y.numerator}"


def solve(text: str) -> tuple[str, str]:
    determined = solve_determined_locations(text)
    return format_coords(determined["SHOVEL"]), format_coords(determined["X"])


def main() -> None:
    ex1 = solve_determined_locations(EXAMPLE_PART1)
    assert format_coords(ex1["SHOVEL"]) == "10185,13797"

    ex2 = solve_determined_locations(EXAMPLE_UNCERTAINTY)
    assert format_coords(ex2["X"]) == "110,180"

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day07" / "puzzle_input.txt"
    puzzle_text = input_path.read_text(encoding="utf-8")

    part1_ans, part2_ans = solve(puzzle_text)
    print(f"Part 1: {part1_ans}")
    print(f"Part 2: {part2_ans}")


if __name__ == "__main__":
    main()
