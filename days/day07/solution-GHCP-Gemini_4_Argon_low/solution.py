from fractions import Fraction
from pathlib import Path
import re


def solve_locations(text: str) -> dict[str, tuple[int, int]]:
    lines = [line.strip() for line in text.strip().splitlines() if line.strip()]
    nodes = sorted(set(re.findall(r"\b[A-Z]+\b", text)))
    node_idx = {n: i for i, n in enumerate(nodes)}

    eqs: list[tuple[dict[int, Fraction], Fraction, Fraction]] = []
    for line in lines:
        if m := re.match(r"^([A-Z]+) is at (-?\d+),(-?\d+)$", line):
            loc, x, y = m.groups()
            eqs.append(({node_idx[loc]: Fraction(1)}, Fraction(int(x)), Fraction(int(y))))
        elif m := re.match(r"^([A-Z]+) is ([+-]\d+),([+-]\d+) from ([A-Z]+)$", line):
            y_loc, dx, dy, x_loc = m.groups()
            row: dict[int, Fraction] = {node_idx[y_loc]: Fraction(1)}
            row[node_idx[x_loc]] = row.get(node_idx[x_loc], Fraction(0)) - Fraction(1)
            eqs.append((row, Fraction(int(dx)), Fraction(int(dy))))
        elif m := re.match(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$", line):
            z_loc, x_loc, y_loc = m.groups()
            row = {node_idx[z_loc]: Fraction(2)}
            row[node_idx[x_loc]] = row.get(node_idx[x_loc], Fraction(0)) - Fraction(1)
            row[node_idx[y_loc]] = row.get(node_idx[y_loc], Fraction(0)) - Fraction(1)
            eqs.append((row, Fraction(0), Fraction(0)))
        else:
            raise ValueError(f"Unrecognized line: {line}")

    pivots: dict[int, tuple[dict[int, Fraction], Fraction, Fraction]] = {}
    for row, rx, ry in eqs:
        for p_col in sorted(pivots.keys()):
            if p_col in row and row[p_col] != 0:
                factor = row[p_col]
                p_row, prx, pry = pivots[p_col]
                for c, val in p_row.items():
                    row[c] = row.get(c, Fraction(0)) - factor * val
                    if row[c] == 0:
                        del row[c]
                rx -= factor * prx
                ry -= factor * pry
        if not row:
            continue
        p_col = min(row.keys())
        inv = Fraction(1) / row[p_col]
        for c in list(row.keys()):
            row[c] *= inv
        rx *= inv
        ry *= inv
        for o_col, (o_row, orx, ory) in list(pivots.items()):
            if p_col in o_row:
                factor = o_row[p_col]
                for c, val in row.items():
                    o_row[c] = o_row.get(c, Fraction(0)) - factor * val
                    if o_row[c] == 0:
                        del o_row[c]
                orx -= factor * rx
                ory -= factor * ry
                pivots[o_col] = (o_row, orx, ory)
        pivots[p_col] = (row, rx, ry)

    solved: dict[str, tuple[int, int]] = {}
    for col, (row, rx, ry) in pivots.items():
        if len(row) == 1:
            solved[nodes[col]] = (int(rx), int(ry))
    return solved


def format_coord(coords: dict[str, tuple[int, int]], name: str) -> str:
    x, y = coords[name]
    return f"{x},{y}"


EXAMPLE_1 = """\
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
    ex_coords = solve_locations(EXAMPLE_1)
    assert format_coord(ex_coords, "SHOVEL") == "10185,13797"

    input_path = Path("inputs/day07/puzzle_input.txt")
    text = input_path.read_text()
    coords = solve_locations(text)
    print("Part 1:", format_coord(coords, "SHOVEL"))
    print("Part 2:", format_coord(coords, "X"))


if __name__ == "__main__":
    main()
