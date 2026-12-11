from __future__ import annotations

import re
from fractions import Fraction
from pathlib import Path

P_AT = re.compile(r"^([A-Z]+) is at (-?\d+),(-?\d+)$")
P_FROM = re.compile(r"^([A-Z]+) is ([+-]\d+),([+-]\d+) from ([A-Z]+)$")
P_BET = re.compile(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$")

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


def parse_instructions(text: str):
    eqs = []
    for raw_line in text.strip().splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if m := P_AT.match(line):
            v, x, y = m.groups()
            eqs.append(("at", v, Fraction(int(x)), Fraction(int(y))))
        elif m := P_FROM.match(line):
            y_v, dx, dy, x_v = m.groups()
            eqs.append(("from", y_v, Fraction(int(dx)), Fraction(int(dy)), x_v))
        elif m := P_BET.match(line):
            z, x, y = m.groups()
            eqs.append(("bet", z, x, y))
        else:
            raise ValueError(f"Unrecognized instruction: {line!r}")
    return eqs


def format_coord(pt: tuple[Fraction, Fraction]) -> str:
    x, y = pt
    assert x.denominator == 1 and y.denominator == 1, f"Non-integer coordinate: {pt}"
    return f"{x.numerator},{y.numerator}"


def solve_all_determined(text: str) -> dict[str, tuple[Fraction, Fraction]]:
    eqs = parse_instructions(text)
    vars_set: set[str] = set()
    for eq in eqs:
        if eq[0] == "at":
            vars_set.add(eq[1])
        elif eq[0] == "from":
            vars_set.update((eq[1], eq[4]))
        elif eq[0] == "bet":
            vars_set.update((eq[1], eq[2], eq[3]))

    var_list = sorted(vars_set)
    var_idx = {v: i for i, v in enumerate(var_list)}

    # Maintain sparse RREF: pivots[col] = (row_dict, bx, by)
    # Invariant: each pivot row has {col: 1} plus only non-pivot columns.
    pivots: dict[int, tuple[dict[int, Fraction], Fraction, Fraction]] = {}

    for eq in eqs:
        kind = eq[0]
        if kind == "at":
            _, v, x, y = eq
            d: dict[int, Fraction] = {var_idx[v]: Fraction(1)}
            bx, by = x, y
        elif kind == "from":
            _, y_v, dx, dy, x_v = eq
            d = {}
            for name, coeff in ((y_v, Fraction(1)), (x_v, Fraction(-1))):
                idx = var_idx[name]
                d[idx] = d.get(idx, Fraction(0)) + coeff
            d = {k: val for k, val in d.items() if val != 0}
            bx, by = dx, dy
        elif kind == "bet":
            _, z, x, y = eq
            d = {}
            for name, coeff in ((z, Fraction(2)), (x, Fraction(-1)), (y, Fraction(-1))):
                idx = var_idx[name]
                d[idx] = d.get(idx, Fraction(0)) + coeff
            d = {k: val for k, val in d.items() if val != 0}
            bx, by = Fraction(0), Fraction(0)
        else:
            raise ValueError(f"Unknown equation kind: {kind}")

        for k in [k for k in list(d.keys()) if k in pivots]:
            factor = d.pop(k)
            pd, pbx, pby = pivots[k]
            for pk, pv in pd.items():
                if pk == k:
                    continue
                nv = d.get(pk, Fraction(0)) - factor * pv
                if nv == 0:
                    d.pop(pk, None)
                else:
                    d[pk] = nv
            bx -= factor * pbx
            by -= factor * pby

        if not d:
            if bx != 0 or by != 0:
                raise ValueError(f"Inconsistent system: 0 = ({bx}, {by})")
            continue

        c = min(d.keys())
        inv = Fraction(1) / d[c]
        d = {k: val * inv for k, val in d.items()}
        bx *= inv
        by *= inv

        for pc, (pd, pbx, pby) in list(pivots.items()):
            if c in pd:
                f = pd.pop(c)
                for k, val in d.items():
                    if k == c:
                        continue
                    nv = pd.get(k, Fraction(0)) - f * val
                    if nv == 0:
                        pd.pop(k, None)
                    else:
                        pd[k] = nv
                pbx -= f * bx
                pby -= f * by
                pivots[pc] = (pd, pbx, pby)

        pivots[c] = (d, bx, by)

    return {
        var_list[c]: (bx, by)
        for c, (d, bx, by) in pivots.items()
        if len(d) == 1
    }


def solve_part1(text: str) -> str:
    known = solve_all_determined(text)
    return format_coord(known["SHOVEL"])


def solve_part2(text: str) -> str:
    known = solve_all_determined(text)
    return format_coord(known["X"])


def run_tests() -> None:
    assert solve_part1(EXAMPLE_PART1) == "10185,13797"
    # Test cancellation of underdetermined ("quantum uncertain") locations
    underdetermined_example = """\
A is at 100,200
M is between U and A
M is between U and X
"""
    assert solve_part2(underdetermined_example) == "100,200"


def main() -> None:
    run_tests()
    repo_root = Path(__file__).resolve().parents[3]
    puzzle_input = (repo_root / "inputs" / "day07" / "puzzle_input.txt").read_text()
    known = solve_all_determined(puzzle_input)
    print(f"Part 1: {format_coord(known['SHOVEL'])}")
    print(f"Part 2: {format_coord(known['X'])}")


if __name__ == "__main__":
    main()
