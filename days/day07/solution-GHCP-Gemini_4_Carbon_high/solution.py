from __future__ import annotations

from fractions import Fraction
from pathlib import Path
import re
import sys

AT_RE = re.compile(r"^([A-Z]+) is at ([+-]?\d+),([+-]?\d+)$")
FROM_RE = re.compile(r"^([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)$")
BETWEEN_RE = re.compile(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$")

Coord = tuple[Fraction, Fraction]
Equation = (
    tuple[str, str, int, int]
    | tuple[str, str, int, int, str]
    | tuple[str, str, str, str]
)


def parse_instructions(text: str) -> list[Equation]:
    equations: list[Equation] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if m := AT_RE.match(line):
            loc, x, y = m.groups()
            equations.append(("at", loc, int(x), int(y)))
        elif m := FROM_RE.match(line):
            loc, dx, dy, ref = m.groups()
            equations.append(("from", loc, int(dx), int(dy), ref))
        elif m := BETWEEN_RE.match(line):
            loc, a, b = m.groups()
            equations.append(("between", loc, a, b))
        else:
            raise ValueError(f"Unrecognized instruction: {line}")
    return equations


def solve_determined_locations(equations: list[Equation]) -> dict[str, Coord]:
    nodes_set: set[str] = set()
    for eq in equations:
        if eq[0] == "at":
            nodes_set.add(eq[1])
        elif eq[0] == "from":
            nodes_set.update((eq[1], eq[4]))
        elif eq[0] == "between":
            nodes_set.update((eq[1], eq[2], eq[3]))

    nodes = sorted(nodes_set)
    col_idx = {name: i for i, name in enumerate(nodes)}

    # Sparse Reduced Row Echelon Form (RREF): pivot_col -> (row_coeffs, rhs_x, rhs_y).
    # Invariant: every stored pivot row has coeff 1 at pivot_col and 0 at all other pivot_cols.
    pivots: dict[int, tuple[dict[int, Fraction], Fraction, Fraction]] = {}

    for eq in equations:
        kind = eq[0]
        if kind == "at":
            _, loc, x, y = eq
            row: dict[int, Fraction] = {col_idx[loc]: Fraction(1)}
            rx, ry = Fraction(x), Fraction(y)
        elif kind == "from":
            _, loc, dx, dy, ref = eq
            row = {}
            row[col_idx[loc]] = row.get(col_idx[loc], Fraction(0)) + 1
            row[col_idx[ref]] = row.get(col_idx[ref], Fraction(0)) - 1
            row = {k: v for k, v in row.items() if v != 0}
            rx, ry = Fraction(dx), Fraction(dy)
        elif kind == "between":
            _, loc, a, b = eq
            row = {}
            for name, weight in ((loc, 2), (a, -1), (b, -1)):
                c = col_idx[name]
                row[c] = row.get(c, Fraction(0)) + weight
            row = {k: v for k, v in row.items() if v != 0}
            rx, ry = Fraction(0), Fraction(0)
        else:
            raise ValueError(f"Unknown equation type: {kind}")

        for pcol in [k for k in list(row.keys()) if k in pivots]:
            factor = row.pop(pcol)
            prow, prx, pry = pivots[pcol]
            for k, coeff in prow.items():
                if k == pcol:
                    continue
                new_val = row.get(k, Fraction(0)) - factor * coeff
                if new_val == 0:
                    row.pop(k, None)
                else:
                    row[k] = new_val
            rx -= factor * prx
            ry -= factor * pry

        if not row:
            if rx != 0 or ry != 0:
                raise ValueError(f"Inconsistent equation system at {eq}")
            continue

        pcol = min(row.keys())
        inv = Fraction(1) / row[pcol]
        row = {k: coeff * inv for k, coeff in row.items()}
        rx *= inv
        ry *= inv

        for other_pcol, (orow, orx, ory) in list(pivots.items()):
            if pcol in orow:
                factor = orow.pop(pcol)
                for k, coeff in row.items():
                    if k == pcol:
                        continue
                    new_val = orow.get(k, Fraction(0)) - factor * coeff
                    if new_val == 0:
                        orow.pop(k, None)
                    else:
                        orow[k] = new_val
                pivots[other_pcol] = (orow, orx - factor * rx, ory - factor * ry)

        pivots[pcol] = (row, rx, ry)

    return {
        nodes[pcol]: (rx, ry)
        for pcol, (row, rx, ry) in pivots.items()
        if len(row) == 1
    }


def format_coord(coord: Coord) -> str:
    x, y = coord
    if x.denominator != 1 or y.denominator != 1:
        raise ValueError(f"Expected integer coordinates, got {coord}")
    return f"{x.numerator},{y.numerator}"


def solve_part1(text: str) -> str:
    known = solve_determined_locations(parse_instructions(text))
    if "SHOVEL" not in known:
        raise KeyError("Could not determine coordinates of SHOVEL")
    return format_coord(known["SHOVEL"])


def solve_part2(text: str) -> str:
    known = solve_determined_locations(parse_instructions(text))
    if "X" not in known:
        raise KeyError("Could not determine coordinates of X")
    return format_coord(known["X"])


def main() -> None:
    input_path = (
        Path(sys.argv[1])
        if len(sys.argv) > 1
        else Path(__file__).resolve().parents[3] / "inputs" / "day07" / "puzzle_input.txt"
    )
    text = input_path.read_text(encoding="utf-8")
    known = solve_determined_locations(parse_instructions(text))
    print(f"Part 1: {format_coord(known['SHOVEL'])}")
    print(f"Part 2: {format_coord(known['X'])}")


if __name__ == "__main__":
    main()
