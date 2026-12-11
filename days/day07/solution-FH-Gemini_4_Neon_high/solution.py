from __future__ import annotations

import re
from fractions import Fraction
from pathlib import Path

RE_AT = re.compile(r"^([A-Z]+) is at ([+-]?\d+),([+-]?\d+)$")
RE_FROM = re.compile(r"^([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)$")
RE_BETWEEN = re.compile(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$")


def parse_instructions(text: str) -> list[tuple]:
    instructions = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if m := RE_AT.match(line):
            instructions.append(("at", m.group(1), int(m.group(2)), int(m.group(3))))
        elif m := RE_FROM.match(line):
            instructions.append(("from", m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)))
        elif m := RE_BETWEEN.match(line):
            instructions.append(("between", m.group(1), m.group(2), m.group(3)))
        else:
            raise ValueError(f"Unrecognized instruction: {line!r}")
    return instructions


def solve_linear_system(instructions: list[tuple]) -> dict[str, tuple[Fraction, Fraction]]:
    """Compute exact RREF of the 2D linear system and return uniquely determined locations."""
    pivots: dict[str, tuple[dict[str, Fraction], Fraction, Fraction]] = {}
    var_to_pivots: dict[str, set[str]] = {}

    for instr in instructions:
        kind = instr[0]
        if kind == "at":
            _, name, x, y = instr
            row: dict[str, Fraction] = {name: Fraction(1)}
            rx, ry = Fraction(x), Fraction(y)
        elif kind == "from":
            _, y_var, dx, dy, x_var = instr
            row = {} if y_var == x_var else {y_var: Fraction(1), x_var: Fraction(-1)}
            rx, ry = Fraction(dx), Fraction(dy)
        elif kind == "between":
            _, z_var, a_var, b_var = instr
            row = {}
            row[z_var] = row.get(z_var, Fraction(0)) + 2
            row[a_var] = row.get(a_var, Fraction(0)) - 1
            row[b_var] = row.get(b_var, Fraction(0)) - 1
            row = {k: v for k, v in row.items() if v != 0}
            rx, ry = Fraction(0), Fraction(0)
        else:
            raise ValueError(f"Unknown instruction type: {kind}")

        # Eliminate existing pivot variables from this row
        for k in list(row.keys()):
            if k in pivots and k in row:
                coeff = row.pop(k)
                p_row, p_rx, p_ry = pivots[k]
                rx -= coeff * p_rx
                ry -= coeff * p_ry
                for pk, pv in p_row.items():
                    nv = row.get(pk, Fraction(0)) - coeff * pv
                    if nv == 0:
                        row.pop(pk, None)
                    else:
                        row[pk] = nv

        if not row:
            if rx != 0 or ry != 0:
                raise ValueError(f"Inconsistent system at instruction {instr}")
            continue

        # Pick pivot variable appearing in the fewest existing pivot rows
        piv = min(row, key=lambda v: len(var_to_pivots.get(v, ())))
        inv_c = Fraction(1) / row.pop(piv)
        row = {k: v * inv_c for k, v in row.items()}
        rx *= inv_c
        ry *= inv_c

        # Back-substitute piv out of all existing pivot rows
        for ap in list(var_to_pivots.pop(piv, set())):
            ap_row, ap_rx, ap_ry = pivots[ap]
            coeff = ap_row.pop(piv, Fraction(0))
            if coeff == 0:
                continue
            ap_rx -= coeff * rx
            ap_ry -= coeff * ry
            for k, v in row.items():
                nv = ap_row.get(k, Fraction(0)) - coeff * v
                if nv == 0:
                    if k in ap_row:
                        del ap_row[k]
                        var_to_pivots[k].discard(ap)
                else:
                    ap_row[k] = nv
                    var_to_pivots.setdefault(k, set()).add(ap)
            pivots[ap] = (ap_row, ap_rx, ap_ry)

        pivots[piv] = (row, rx, ry)
        for k in row:
            var_to_pivots.setdefault(k, set()).add(piv)

    return {var: (rx, ry) for var, (row, rx, ry) in pivots.items() if not row}


def format_coord(coord: tuple[Fraction, Fraction], name: str) -> str:
    x, y = coord
    if x.denominator != 1 or y.denominator != 1:
        raise ValueError(f"Non-integer coordinates for {name}: {x},{y}")
    return f"{int(x)},{int(y)}"


def solve_target(text: str, target: str) -> str:
    instructions = parse_instructions(text)
    solved = solve_linear_system(instructions)
    if target not in solved:
        raise ValueError(f"Target {target!r} is not uniquely determined")
    return format_coord(solved[target], target)


def solve_part1(text: str) -> str:
    return solve_target(text, "SHOVEL")


def solve_part2(text: str) -> str:
    return solve_target(text, "X")


EXAMPLE = """\
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""

COUPLED_EXAMPLE = """\
P is between Q and X
P is between Q and R
S is between R and T
T is +10,-20 from S
R is between S and U
U is at 100,200
"""


def main() -> None:
    assert solve_part1(EXAMPLE) == "10185,13797", solve_part1(EXAMPLE)
    # In COUPLED_EXAMPLE:
    # 2*S = R + T and T = S + (10,-20) => S = R + (10,-20) => R = S - (10,-20)
    # 2*R = S + U => 2*R = (R + (10,-20)) + (100,200) => R = (110,180)
    # P = (Q+X)/2 = (Q+R)/2 => X = R = (110,180)
    assert solve_part2(COUPLED_EXAMPLE) == "110,180", solve_part2(COUPLED_EXAMPLE)

    input_path = Path("inputs/day07/puzzle_input.txt")
    text = input_path.read_text()
    instructions = parse_instructions(text)
    solved = solve_linear_system(instructions)

    print("Part 1:", format_coord(solved["SHOVEL"], "SHOVEL"))
    print("Part 2:", format_coord(solved["X"], "X"))


if __name__ == "__main__":
    main()
