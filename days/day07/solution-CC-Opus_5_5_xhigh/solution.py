"""Advent of Code 2026 day 7: Lava Flows.

The input may define a location more than once (and refer to undefined ones),
so positions are resolved by fixpoint propagation: any definition whose
dependencies are known yields a position, and all definitions that can be
evaluated must agree.
"""

import re
from collections import defaultdict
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

RE_AT = re.compile(r"^([A-Z]+) is at ([+-]?\d+),([+-]?\d+)$")
RE_FROM = re.compile(r"^([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)$")
RE_BETWEEN = re.compile(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$")


def parse(text):
    rules = defaultdict(list)
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        if m := RE_AT.match(line):
            rules[m[1]].append(("at", int(m[2]), int(m[3])))
        elif m := RE_FROM.match(line):
            rules[m[1]].append(("from", int(m[2]), int(m[3]), m[4]))
        elif m := RE_BETWEEN.match(line):
            rules[m[1]].append(("between", m[2], m[3]))
        else:
            raise ValueError(f"unparsed line: {line!r}")
    return rules


def evaluate(rule, known):
    """Position given by one definition, or None if a dependency is unknown."""
    if rule[0] == "at":
        return (Fraction(rule[1]), Fraction(rule[2]))
    if rule[0] == "from":
        base = known.get(rule[3])
        if base is None:
            return None
        return (base[0] + rule[1], base[1] + rule[2])
    a, b = known.get(rule[1]), known.get(rule[2])
    if a is None or b is None:
        return None
    return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)


def resolve_all(rules):
    known = {}
    changed = True
    while changed:
        changed = False
        for name, defs in rules.items():
            for rule in defs:
                pos = evaluate(rule, known)
                if pos is None:
                    continue
                if name not in known:
                    known[name] = pos
                    changed = True
                elif known[name] != pos:
                    raise ValueError(f"conflicting positions for {name}: {known[name]} vs {pos}")
    return known


def equations(rules):
    """Each definition as a linear equation: ({name: coeff}, (rhs_x, rhs_y))."""
    zero = (Fraction(0), Fraction(0))
    for name, defs in rules.items():
        for rule in defs:
            coeffs = defaultdict(Fraction)
            coeffs[name] += 1
            if rule[0] == "at":
                rhs = (Fraction(rule[1]), Fraction(rule[2]))
            elif rule[0] == "from":
                coeffs[rule[3]] -= 1
                rhs = (Fraction(rule[1]), Fraction(rule[2]))
            else:
                coeffs[name] += 1
                coeffs[rule[1]] -= 1
                coeffs[rule[2]] -= 1
                rhs = zero
            yield {k: v for k, v in coeffs.items() if v}, rhs


def solve_linear(rules):
    """Exact sparse Gauss-Jordan elimination over all definitions.

    Returns {name: position} for every location whose position is uniquely
    determined by the full system (x and y share the same coefficients).
    """
    pivots = {}  # pivot var -> (coeffs with pivot coeff 1, rhs); fully reduced
    users = defaultdict(set)  # var -> pivot vars whose row contains it
    for coeffs, (rx, ry) in equations(rules):
        coeffs = dict(coeffs)
        for var in [v for v in coeffs if v in pivots]:
            c = coeffs.pop(var, None)
            if not c:
                continue
            prow, (px, py) = pivots[var]
            for k, v in prow.items():
                if k == var:
                    continue
                nv = coeffs.get(k, 0) - c * v
                if nv:
                    coeffs[k] = nv
                else:
                    coeffs.pop(k, None)
            rx -= c * px
            ry -= c * py
        if not coeffs:
            if rx or ry:
                raise ValueError("inconsistent instructions")
            continue
        piv = next(iter(coeffs))
        c = coeffs[piv]
        coeffs = {k: v / c for k, v in coeffs.items()}
        rx, ry = rx / c, ry / c
        # eliminate the new pivot from all existing rows that use it
        for other in list(users[piv]):
            orow, (ox, oy) = pivots[other]
            f = orow.pop(piv)
            for k, v in coeffs.items():
                if k == piv:
                    continue
                nv = orow.get(k, 0) - f * v
                if nv:
                    if k not in orow:
                        users[k].add(other)
                    orow[k] = nv
                else:
                    if k in orow:
                        del orow[k]
                        users[k].discard(other)
            pivots[other] = (orow, (ox - f * rx, oy - f * ry))
        del users[piv]
        pivots[piv] = (coeffs, (rx, ry))
        for k in coeffs:
            if k != piv:
                users[k].add(piv)
    return {var: rhs for var, (row, rhs) in pivots.items() if len(row) == 1}


def fmt(pos):
    return ",".join(str(v.numerator) if v.denominator == 1 else str(v) for v in pos)


def part1(text):
    known = resolve_all(parse(text))
    if "SHOVEL" not in known:
        raise ValueError("SHOVEL cannot be located")
    return fmt(known["SHOVEL"])


def part2(text):
    known = solve_linear(parse(text))
    if "X" not in known:
        raise ValueError("X is not uniquely determined")
    return fmt(known["X"])


# Small check for Part Two: X only appears as an endpoint of "between", and is
# pinned down only by combining several instructions (and running them backwards).
EXAMPLE2 = """\
A is at 0,0
M is between A and X
M is between A and T
T is +3,-4 from P
Q is between P and R
R is at 10,10
Q is at 6,2
"""


def main():
    assert part1(EXAMPLE) == "10185,13797", part1(EXAMPLE)
    known = solve_linear(parse(EXAMPLE))
    assert fmt(known["SHOVEL"]) == "10185,13797", known.get("SHOVEL")
    assert "G" not in known and "H" not in known
    # P = 2Q - R = (2,-6); T = (5,-10); M = (2.5,-5); X = 2M - A = (5,-10)
    assert part2(EXAMPLE2) == "5,-10", part2(EXAMPLE2)

    text = INPUT.read_text()
    print("Part 1:", part1(text))
    linear = solve_linear(parse(text))
    forward = resolve_all(parse(text))
    assert all(linear[k] == v for k, v in forward.items()), "solvers disagree"
    print("Part 2:", part2(text))


if __name__ == "__main__":
    main()
