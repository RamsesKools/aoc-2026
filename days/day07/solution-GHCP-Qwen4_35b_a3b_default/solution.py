"""Advent of Code 2026 Day 7: Lava Flows.

Part One: resolve the SHOVEL location through the instruction chain.
Part Two: the instructions form a (consistent) linear system; solve it
exactly with rational Gauss-Jordan to find the location X, which is not
on a clean dependency chain.
"""

import re
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

PAT_AT = re.compile(r"^(\w+) is at (-?\d+),(-?\d+)$")
PAT_FROM = re.compile(r"^(\w+) is ([+-]\d+),([+-]\d+) from (\w+)$")
PAT_MID = re.compile(r"^(\w+) is between (\w+) and (\w+)$")


def parse(lines):
    parsed = []
    for ln in lines:
        ln = ln.strip()
        if not ln:
            continue
        m = PAT_AT.match(ln)
        if m:
            parsed.append(("at", m.group(1), None, int(m.group(2)), int(m.group(3))))
            continue
        m = PAT_FROM.match(ln)
        if m:
            parsed.append(("from", m.group(1), m.group(4),
                           int(m.group(2)), int(m.group(3))))
            continue
        m = PAT_MID.match(ln)
        if m:
            parsed.append(("mid", m.group(1), (m.group(2), m.group(3)),
                           None, None))
            continue
        raise ValueError(f"Unparsed line: {ln!r}")
    return parsed


# ---------------------------------------------------------------- part one

def resolve(name, defs, cache=None, stack=None):
    """Resolve a location by following its (unique) definition chain."""
    if cache is None:
        cache = {}
    if stack is None:
        stack = set()
    if name in cache:
        return cache[name]
    if name in stack:
        raise ValueError(f"Cycle detected at {name!r}")
    options = defs.get(name)
    if not options:
        raise ValueError(f"No definition for {name!r}")
    if len(options) > 1:
        raise ValueError(f"Conflicting definitions for {name!r}: {options}")
    stack.add(name)
    try:
        d = options[0]
        if d[0] == "at":
            result = d[1]
        elif d[0] == "from":
            _, (dx, dy), base = d
            bx, by = resolve(base, defs, cache, stack)
            result = (bx + dx, by + dy)
        else:
            _, a, b = d
            ax, ay = resolve(a, defs, cache, stack)
            bx, by = resolve(b, defs, cache, stack)
            if (ax + bx) % 2 or (ay + by) % 2:
                raise ValueError(f"Midpoint of {a!r} and {b!r} is not integral")
            result = ((ax + bx) // 2, (ay + by) // 2)
        cache[name] = result
        return result
    finally:
        stack.discard(name)


def find_shovel(parsed):
    defs = defaultdict(list)
    for kind, a, ref, v3, v4 in parsed:
        if kind == "at":
            defs[a].append(("at", (v3, v4)))
        elif kind == "from":
            defs[a].append(("from", (v3, v4), ref))
        else:
            defs[a].append(("mid", ref[0], ref[1]))
    return resolve("SHOVEL", defs)


# ---------------------------------------------------------------- part two
# Every instruction is a linear equation over the coordinates.  Solve the
# whole system exactly (rational Gauss-Jordan) and read off X.  X is
# determined when its fully substituted expression has no free variables.

def rref(eqs):
    """Gauss-Jordan over dict rows.  Raises ValueError if inconsistent.
    Returns (pivots, free) where pivots[v] = (rhs, {var: coef}) meaning
    v = rhs - sum(coef * var)."""
    rows = [[{v: Fraction(c) for v, c in row.items()}, Fraction(r)]
            for row, r in eqs]
    is_pivot = [False] * len(rows)
    pivot_var = [None] * len(rows)
    pivot_of = {}
    n = len(rows)
    progressed = True
    while progressed:
        progressed = False
        for i in range(n):
            if is_pivot[i]:
                continue
            row, rhs = rows[i]
            pv = next((v for v in row if v not in pivot_of), None)
            if pv is None:
                if rhs != 0:
                    raise ValueError("inconsistent system")
                continue
            lead = row[pv]
            rows[i] = ({v: c / lead for v, c in row.items()}, rhs / lead)
            row, rhs = rows[i]
            pivot_of[pv] = i
            is_pivot[i] = True
            pivot_var[i] = pv
            for j in range(n):
                if j == i:
                    continue
                r2, s2 = rows[j]
                if pv in r2:
                    f = r2[pv]
                    nr2 = {v: c - f * row.get(v, Fraction(0))
                           for v, c in r2.items()}
                    for v in row:
                        if v != pv and v not in nr2:
                            nr2[v] = -f * row[v]
                    rows[j] = ({v: c for v, c in nr2.items() if c != 0},
                               s2 - f * rhs)
            progressed = True
            break
    pivots = {}
    for i in range(n):
        if is_pivot[i]:
            row, rhs = rows[i]
            pivots[pivot_var[i]] = (rhs, {v: c for v, c in row.items()
                                          if v != pivot_var[i]})
    allvars = set()
    for c, _ in eqs:
        allvars.update(c)
    return pivots, allvars - set(pivots)


def full_expression(pivots, target):
    """Express target as (const, {free var: coef}), substituting pivots."""
    memo = {}

    def sub(w):
        if w in memo:
            return memo[w]
        if w not in pivots:  # free variable: w = 0 + 1*w
            memo[w] = (Fraction(0), {w: Fraction(1)})
            return memo[w]
        rhs, others = pivots[w]
        const = rhs
        coef = {}
        for ov, oc in others.items():
            c0, oo = sub(ov)
            const += -oc * c0
            for k, ck in oo.items():
                coef[k] = coef.get(k, Fraction(0)) + (-oc) * ck
        memo[w] = (const, coef)
        return memo[w]

    return sub(target)


def find_x(parsed):
    coords = []
    for coord in (0, 1):
        eqs = []
        for kind, a, ref, v3, v4 in parsed:
            if kind == "at":
                eqs.append(({a: 1}, Fraction(v3 if coord == 0 else v4)))
            elif kind == "from":
                eqs.append(({a: 1, ref: -1},
                            Fraction(v3 if coord == 0 else v4)))
            else:
                b, c = ref
                eqs.append(({a: 2, b: -1, c: -1}, Fraction(0)))
        pivots, free = rref(eqs)
        const, coef = full_expression(pivots, "X")
        if coef:
            raise ValueError("X is not uniquely determined")
        coords.append(const)
    return (coords[0], coords[1])


# ------------------------------------------------------------------ tests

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


def main():
    assert find_shovel(parse(EXAMPLE.splitlines())) == (10185, 13797), \
        "part one example failed"

    repo_root = Path(__file__).resolve().parents[3]
    lines = (repo_root / "inputs" / "day07" / "puzzle_input.txt") \
        .read_text().splitlines()
    parsed = parse(lines)

    print("SHOVEL:", ",".join(map(str, find_shovel(parsed))))
    print("X:", ",".join(map(str, find_x(parsed))))


if __name__ == "__main__":
    sys.exit(main())
