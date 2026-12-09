import re
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

AT = re.compile(r"^([A-Z]+) is at (-?\d+),(-?\d+)$")
FROM = re.compile(r"^([A-Z]+) is ([-+]\d+),([-+]\d+) from ([A-Z]+)$")
BETWEEN = re.compile(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$")


def parse(text):
    """Return a list of constraints; a location may be described several times."""
    cons = []
    for line in text.strip().splitlines():
        line = line.strip()
        if m := AT.match(line):
            cons.append(("at", m[1], (int(m[2]), int(m[3]))))
        elif m := FROM.match(line):
            cons.append(("from", m[1], int(m[2]), int(m[3]), m[4]))
        elif m := BETWEEN.match(line):
            cons.append(("between", m[1], m[2], m[3]))
        else:
            raise ValueError(f"bad line: {line!r}")
    return cons


def locate(cons, target="SHOVEL"):
    """Propagate constraints in every direction until nothing new is learned."""
    known = {}
    conflicts = []

    def setpos(name, pos):
        if name in known:
            if known[name] != pos:
                conflicts.append((name, known[name], pos))
            return False
        known[name] = pos
        return True

    changed = True
    while changed:
        changed = False
        for c in cons:
            if c[0] == "at":
                changed |= setpos(c[1], (Fraction(c[2][0]), Fraction(c[2][1])))
            elif c[0] == "from":
                _, y, dx, dy, x = c
                if x in known:
                    changed |= setpos(y, (known[x][0] + dx, known[x][1] + dy))
                if y in known:
                    changed |= setpos(x, (known[y][0] - dx, known[y][1] - dy))
            else:
                _, z, a, b = c
                if a in known and b in known:
                    changed |= setpos(
                        z,
                        ((known[a][0] + known[b][0]) / 2, (known[a][1] + known[b][1]) / 2),
                    )
                if z in known and a in known:
                    changed |= setpos(b, (2 * known[z][0] - known[a][0], 2 * known[z][1] - known[a][1]))
                if z in known and b in known:
                    changed |= setpos(a, (2 * known[z][0] - known[b][0], 2 * known[z][1] - known[b][1]))
    if conflicts:
        print("conflicts:", conflicts[:5], len(conflicts), file=sys.stderr)
    return known[target]


def fmt(pos):
    x, y = pos
    f = lambda v: str(v.numerator) if v.denominator == 1 else str(float(v))
    return f"{f(x)},{f(y)}"


def part1(text):
    return fmt(locate(parse(text)))


def solve_linear(cons, target):
    """Solve all constraints as a linear system (per axis) by Gauss-Jordan
    elimination over Fractions. Returns the target position, or raises if it
    is not uniquely determined."""
    names = sorted({n for c in cons for n in ([c[1]] + ([c[4]] if c[0] == "from" else list(c[2:4]) if c[0] == "between" else []))})
    idx = {n: i for i, n in enumerate(names)}
    n = len(names)
    result = []
    for axis in (0, 1):
        rows = []  # dict var->coef, plus constant in key -1 (sum coef*var = const)
        for c in cons:
            if c[0] == "at":
                rows.append({idx[c[1]]: Fraction(1), -1: Fraction(c[2][axis])})
            elif c[0] == "from":
                d = c[2 + axis]
                row = {idx[c[1]]: Fraction(1), -1: Fraction(d)}
                row[idx[c[4]]] = row.get(idx[c[4]], 0) - Fraction(1)
                rows.append(row)
            else:
                row = {idx[c[1]]: Fraction(2), -1: Fraction(0)}
                for o in (c[2], c[3]):
                    row[idx[o]] = row.get(idx[o], 0) - Fraction(1)
                rows.append(row)
        pivots = {}  # var -> row
        for row in rows:
            row = {k: v for k, v in row.items() if v != 0}
            for v, pr in pivots.items():
                if v in row:
                    f = row[v]
                    for k, val in pr.items():
                        row[k] = row.get(k, 0) - f * val
                    row = {k: v2 for k, v2 in row.items() if v2 != 0}
            vars_ = [k for k in row if k != -1]
            if not vars_:
                if row.get(-1, 0) != 0:
                    raise ValueError("inconsistent constraints")
                continue
            v = min(vars_)
            f = row[v]
            row = {k: val / f for k, val in row.items()}
            for ov in list(pivots):
                pr = pivots[ov]
                if v in pr:
                    g = pr[v]
                    for k, val in row.items():
                        pr[k] = pr.get(k, 0) - g * val
                    pivots[ov] = {k: v2 for k, v2 in pr.items() if v2 != 0}
            pivots[v] = row
        t = idx[target]
        pr = pivots.get(t)
        if pr is None or any(k not in (t, -1) for k in pr):
            raise ValueError(f"{target} not uniquely determined")
        result.append(pr.get(-1, Fraction(0)))
    return tuple(result)


def part2(text):
    return fmt(solve_linear(parse(text), "X"))


EXAMPLE = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""

if __name__ == "__main__":
    assert part1(EXAMPLE) == "10185,13797", part1(EXAMPLE)
    print("example ok")
    data = (ROOT / "inputs/day07/puzzle_input.txt").read_text()
    print("Part 1:", part1(data))
    print("Part 2:", part2(data))
