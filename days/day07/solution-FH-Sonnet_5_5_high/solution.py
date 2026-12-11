import re
from fractions import Fraction
from pathlib import Path

EXAMPLE = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B"""


def parse(text):
    """Return linear equations as (coeffs {name: Fraction}, const) meaning sum(c*v) = const,
    separately for x (axis 0) and y (axis 1)."""
    eqs = ([], [])
    for line in text.strip().splitlines():
        if m := re.fullmatch(r"([A-Z]+) is at (-?\d+),(-?\d+)", line):
            for ax in (0, 1):
                eqs[ax].append(({m[1]: Fraction(1)}, Fraction(int(m[2 + ax]))))
        elif m := re.fullmatch(r"([A-Z]+) is ([-+]\d+),([-+]\d+) from ([A-Z]+)", line):
            for ax in (0, 1):
                co = {m[1]: Fraction(1)}
                co[m[4]] = co.get(m[4], 0) - 1
                eqs[ax].append((co, Fraction(int(m[2 + ax]))))
        elif m := re.fullmatch(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)", line):
            for ax in (0, 1):
                co = {m[1]: Fraction(1)}
                co[m[2]] = co.get(m[2], 0) - Fraction(1, 2)
                co[m[3]] = co.get(m[3], 0) - Fraction(1, 2)
                eqs[ax].append((co, Fraction(0)))
        else:
            raise ValueError(line)
    return eqs


def solve_axis(eqs, target):
    """Gaussian elimination (sparse, exact). Returns value of target if determined, else None."""
    pivots = {}  # var -> (coeffs, const) with coeff[var] == 1, reduced against earlier pivots

    def reduce(co, k):
        co = {v: c for v, c in co.items() if c != 0}
        changed = True
        while changed:
            changed = False
            for v in list(co):
                if v in pivots and v in co:
                    c = co.pop(v)
                    pc, pk = pivots[v]
                    for u, d in pc.items():
                        if u != v:
                            co[u] = co.get(u, 0) - c * d
                    k -= c * pk
                    co = {u: d for u, d in co.items() if d != 0}
                    changed = True
        return co, k

    for co, k in eqs:
        co, k = reduce(co, k)
        if not co:
            assert k == 0, "inconsistent"
            continue
        v = next(iter(co))
        c = co[v]
        co = {u: d / c for u, d in co.items()}
        pivots[v] = (co, k / c)
    # target determined iff its reduced row has no free variables
    co, k = reduce({target: Fraction(1)}, Fraction(0))
    # reduce gives target = -k - sum(co_others) ... handle: expression co.x = k' form
    if co:
        return None
    return -k


def solve(text, target="SHOVEL"):
    ex, ey = parse(text)
    x, y = solve_axis(ex, target), solve_axis(ey, target)
    assert x is not None and y is not None, "target not uniquely determined"
    assert x.denominator == 1 and y.denominator == 1, (x, y)
    return f"{x},{y}"


if __name__ == "__main__":
    assert solve(EXAMPLE) == "10185,13797", solve(EXAMPLE)
    path = Path(__file__).resolve().parents[3] / "inputs/day07/puzzle_input.txt"
    text = path.read_text()
    print("Part 1:", solve(text))
    print("Part 2:", solve(text, "X"))
