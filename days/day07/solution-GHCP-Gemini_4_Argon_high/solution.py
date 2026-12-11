from fractions import Fraction
from pathlib import Path
import re

AT_RE = re.compile(r"^([A-Z]+) is at (-?\d+),(-?\d+)$")
FROM_RE = re.compile(r"^([A-Z]+) is ([+-]\d+),([+-]\d+) from ([A-Z]+)$")
BETWEEN_RE = re.compile(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$")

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


def solve_locations(text: str) -> dict[str, tuple[int, int]]:
    eqs: list[tuple[dict[str, Fraction], Fraction, Fraction]] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if m := AT_RE.match(line):
            u, cx, cy = m.group(1), int(m.group(2)), int(m.group(3))
            eqs.append(({u: Fraction(1)}, Fraction(cx), Fraction(cy)))
        elif m := FROM_RE.match(line):
            u, dx, dy, v = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)
            eqs.append(({u: Fraction(1), v: Fraction(-1)}, Fraction(dx), Fraction(dy)))
        elif m := BETWEEN_RE.match(line):
            u, v, w = m.group(1), m.group(2), m.group(3)
            d: dict[str, Fraction] = {u: Fraction(2)}
            d[v] = d.get(v, Fraction(0)) - Fraction(1)
            d[w] = d.get(w, Fraction(0)) - Fraction(1)
            d = {k: val for k, val in d.items() if val != 0}
            eqs.append((d, Fraction(0), Fraction(0)))
        else:
            raise ValueError(f"Cannot parse line: {line}")

    pivots: dict[str, tuple[dict[str, Fraction], Fraction, Fraction]] = {}
    for d, rx, ry in eqs:
        curr_d: dict[str, Fraction] = {}
        curr_rx, curr_ry = rx, ry
        for v, c in d.items():
            if v in pivots:
                p_d, p_rx, p_ry = pivots[v]
                curr_rx -= c * p_rx
                curr_ry -= c * p_ry
                for pv, pc in p_d.items():
                    curr_d[pv] = curr_d.get(pv, Fraction(0)) + c * pc
            else:
                curr_d[v] = curr_d.get(v, Fraction(0)) + c
        curr_d = {k: val for k, val in curr_d.items() if val != 0}
        if not curr_d:
            assert curr_rx == 0 and curr_ry == 0, "Inconsistent equations"
            continue

        p_var = next(iter(curr_d))
        p_coeff = curr_d.pop(p_var)
        new_d = {k: -val / p_coeff for k, val in curr_d.items()}
        new_rx = curr_rx / p_coeff
        new_ry = curr_ry / p_coeff

        for ov, (od, orx, ory) in list(pivots.items()):
            if p_var in od:
                oc = od.pop(p_var)
                orx += oc * new_rx
                ory += oc * new_ry
                for nk, nval in new_d.items():
                    od[nk] = od.get(nk, Fraction(0)) + oc * nval
                    if od[nk] == 0:
                        del od[nk]
                pivots[ov] = (od, orx, ory)
        pivots[p_var] = (new_d, new_rx, new_ry)

    resolved: dict[str, tuple[int, int]] = {}
    for v, (d, rx, ry) in pivots.items():
        if not d and rx.denominator == 1 and ry.denominator == 1:
            resolved[v] = (int(rx), int(ry))
    return resolved


def format_coord(coord: tuple[int, int]) -> str:
    return f"{coord[0]},{coord[1]}"


def main() -> None:
    example_res = solve_locations(EXAMPLE_PART1)
    assert format_coord(example_res["SHOVEL"]) == "10185,13797"

    input_path = Path("inputs/day07/puzzle_input.txt")
    puzzle_input = input_path.read_text(encoding="utf-8")
    res = solve_locations(puzzle_input)
    print(f"Part 1: {format_coord(res['SHOVEL'])}")
    print(f"Part 2: {format_coord(res['X'])}")


if __name__ == "__main__":
    main()
