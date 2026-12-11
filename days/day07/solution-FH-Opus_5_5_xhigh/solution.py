"""Advent of Code 2026 day 7: Lava Flows."""

import re
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
INPUT = ROOT / "inputs" / "day07" / "puzzle_input.txt"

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

AT = re.compile(r"^([A-Z]+) is at (-?\d+),(-?\d+)$")
REL = re.compile(r"^([A-Z]+) is ([+-]\d+),([+-]\d+) from ([A-Z]+)$")
MID = re.compile(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$")


def parse(text: str) -> list:
    """Parse every instruction line into a constraint tuple."""
    constraints = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if m := AT.match(line):
            constraints.append(("at", m[1], int(m[2]), int(m[3])))
        elif m := REL.match(line):
            constraints.append(("rel", m[1], int(m[2]), int(m[3]), m[4]))
        elif m := MID.match(line):
            constraints.append(("mid", m[1], m[2], m[3]))
        else:
            raise ValueError(f"unparsed line: {line!r}")
    return constraints


def solve(constraints: list) -> dict:
    """Propagate all constraints (in every direction) to a fixpoint.

    Some locations are described more than once; every derived value must
    agree, otherwise the instructions are inconsistent and we raise.
    """
    known: dict = {}

    def assign(name: str, pos: tuple) -> bool:
        if name in known:
            if known[name] != pos:
                raise ValueError(f"conflict for {name}: {known[name]} vs {pos}")
            return False
        known[name] = pos
        return True

    changed = True
    while changed:
        changed = False
        for c in constraints:
            if c[0] == "at":
                changed |= assign(c[1], (Fraction(c[2]), Fraction(c[3])))
            elif c[0] == "rel":
                _, y, dx, dy, x = c
                if x in known:
                    changed |= assign(y, (known[x][0] + dx, known[x][1] + dy))
                if y in known:
                    changed |= assign(x, (known[y][0] - dx, known[y][1] - dy))
            else:
                _, z, a, b = c
                if a in known and b in known:
                    pa, pb = known[a], known[b]
                    changed |= assign(z, ((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2))
                if z in known and a in known:
                    pz, pa = known[z], known[a]
                    changed |= assign(b, (2 * pz[0] - pa[0], 2 * pz[1] - pa[1]))
                if z in known and b in known:
                    pz, pb = known[z], known[b]
                    changed |= assign(a, (2 * pz[0] - pb[0], 2 * pz[1] - pb[1]))
    return known


def linear_solve(constraints: list) -> dict:
    """Solve the constraints as an exact linear system, one axis at a time.

    Every instruction is a linear equation in the unknown coordinates:
      at:      Y = c
      rel:     Y - X = d
      between: 2Z - A - B = 0
    Sparse Gauss-Jordan elimination over fractions finds every location that
    is uniquely determined, including ones that plain forward propagation
    cannot reach (e.g. "Z is between A and X" and "Z is between A and T"
    imply X = T even when A and Z are unknown).
    """
    result: dict = {}
    for axis in (0, 1):
        pivots: dict = {}  # var -> (row, rhs), row normalised so row[var] == 1
        for c in constraints:
            if c[0] == "at":
                row, rhs = {c[1]: Fraction(1)}, Fraction(c[2 + axis])
            elif c[0] == "rel":
                _, y, dx, dy, x = c
                row, rhs = {y: Fraction(1), x: Fraction(-1)}, Fraction((dx, dy)[axis])
                if x == y:
                    row = {}
            else:
                _, z, a, b = c
                row = {z: Fraction(2)}
                row[a] = row.get(a, Fraction(0)) - 1
                row[b] = row.get(b, Fraction(0)) - 1
                row = {k: v for k, v in row.items() if v}
                rhs = Fraction(0)
            # Reduce the new row by the existing pivots.
            for var in [v for v in row if v in pivots]:
                coef = row.get(var)
                if not coef:
                    continue
                prow, prhs = pivots[var]
                for k, v in prow.items():
                    nv = row.get(k, Fraction(0)) - coef * v
                    if nv:
                        row[k] = nv
                    else:
                        row.pop(k, None)
                rhs -= coef * prhs
            if not row:
                if rhs != 0:
                    raise ValueError(f"inconsistent instruction: {c}")
                continue
            var = next(iter(row))
            c0 = row[var]
            row = {k: v / c0 for k, v in row.items()}
            rhs /= c0
            # Eliminate the new pivot variable from all existing pivot rows.
            for pvar, (prow, prhs) in pivots.items():
                coef = prow.get(var)
                if not coef:
                    continue
                for k, v in row.items():
                    nv = prow.get(k, Fraction(0)) - coef * v
                    if nv:
                        prow[k] = nv
                    else:
                        prow.pop(k, None)
                pivots[pvar] = (prow, prhs - coef * rhs)
            pivots[var] = (row, rhs)
        for var, (row, rhs) in pivots.items():
            if len(row) == 1:
                result.setdefault(var, [None, None])[axis] = rhs
    return {k: tuple(v) for k, v in result.items() if None not in v}


def locate(text: str, target: str) -> tuple:
    constraints = parse(text)
    known = solve(constraints)
    if target in known:
        return known[target]
    known = linear_solve(constraints)
    if target not in known:
        raise ValueError(f"{target} cannot be located")
    return known[target]


def fmt(pos: tuple) -> str:
    parts = []
    for v in pos:
        if v.denominator != 1:
            raise ValueError(f"non-integer coordinate {v}")
        parts.append(str(v.numerator))
    return ",".join(parts)


def part1(text: str) -> str:
    return fmt(locate(text, "SHOVEL"))


def part2(text: str) -> str:
    return fmt(locate(text, "X"))


def check_consistency(text: str) -> None:
    """Propagation and the linear solve must agree wherever both give a value."""
    constraints = parse(text)
    prop, lin = solve(constraints), linear_solve(constraints)
    assert all(lin.get(k) == v for k, v in prop.items()), "solvers disagree"


def main() -> None:
    assert part1(EXAMPLE) == "10185,13797", part1(EXAMPLE)
    text = INPUT.read_text() if len(sys.argv) < 2 else Path(sys.argv[1]).read_text()
    assert linear_solve(parse(EXAMPLE))["SHOVEL"] == (10185, 13797)
    check_consistency(text)
    print("Part 1:", part1(text))
    print("Part 2:", part2(text))


if __name__ == "__main__":
    main()
