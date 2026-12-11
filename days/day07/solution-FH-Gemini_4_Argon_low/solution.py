from fractions import Fraction
from pathlib import Path
import re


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


def solve_linear_system(eqs: list[tuple[dict[str, int], int]]) -> dict[str, Fraction]:
    pivots: dict[str, tuple[dict[str, Fraction], Fraction]] = {}
    for d, rhs in eqs:
        cur_d: dict[str, Fraction] = {}
        cur_rhs = Fraction(rhs)
        for var, coeff in d.items():
            c_frac = Fraction(coeff)
            if var in pivots:
                p_d, p_const = pivots[var]
                cur_rhs -= c_frac * p_const
                for o_var, o_coeff in p_d.items():
                    cur_d[o_var] = cur_d.get(o_var, Fraction(0)) + c_frac * o_coeff
            else:
                cur_d[var] = cur_d.get(var, Fraction(0)) + c_frac
        cur_d = {k: v for k, v in cur_d.items() if v != 0}
        if not cur_d:
            assert cur_rhs == 0, f"Inconsistent equation: 0 = {cur_rhs}"
            continue
        p_var = next(iter(cur_d))
        p_coeff = cur_d.pop(p_var)
        new_d = {k: -v / p_coeff for k, v in cur_d.items()}
        new_const = cur_rhs / p_coeff
        for ex_var, (ex_d, ex_const) in pivots.items():
            if p_var in ex_d:
                c = ex_d.pop(p_var)
                ex_const += c * new_const
                for k, v in new_d.items():
                    ex_d[k] = ex_d.get(k, Fraction(0)) + c * v
                    if ex_d[k] == 0:
                        del ex_d[k]
                pivots[ex_var] = (ex_d, ex_const)
        pivots[p_var] = (new_d, new_const)

    return {var: const for var, (d, const) in pivots.items() if not d}


def solve_all(text: str) -> dict[str, tuple[Fraction, Fraction]]:
    eqs_x = []
    eqs_y = []
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        if m := re.match(r"^([A-Z]+) is at (-?\d+),(-?\d+)$", line):
            name, x, y = m.groups()
            eqs_x.append(({name: 1}, int(x)))
            eqs_y.append(({name: 1}, int(y)))
        elif m := re.match(r"^([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)$", line):
            name, dx, dy, ref = m.groups()
            eqs_x.append(({name: 1, ref: -1}, int(dx)))
            eqs_y.append(({name: 1, ref: -1}, int(dy)))
        elif m := re.match(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$", line):
            name, ref1, ref2 = m.groups()
            eqs_x.append(({name: 2, ref1: -1, ref2: -1}, 0))
            eqs_y.append(({name: 2, ref1: -1, ref2: -1}, 0))
        else:
            raise ValueError(f"Unrecognized line: {line}")

    sx = solve_linear_system(eqs_x)
    sy = solve_linear_system(eqs_y)
    return {k: (sx[k], sy[k]) for k in sx if k in sy}


def format_coord(coords: dict[str, tuple[Fraction, Fraction]], target: str) -> str:
    x, y = coords[target]
    assert x.denominator == 1 and y.denominator == 1, f"Non-integer coordinate for {target}: {x},{y}"
    return f"{int(x)},{int(y)}"


def main():
    ex_coords = solve_all(EXAMPLE_1)
    assert format_coord(ex_coords, "SHOVEL") == "10185,13797"

    input_path = Path("inputs/day07/puzzle_input.txt")
    text = input_path.read_text()
    coords = solve_all(text)
    print(f"Part 1: {format_coord(coords, 'SHOVEL')}")
    print(f"Part 2: {format_coord(coords, 'X')}")


if __name__ == "__main__":
    main()
