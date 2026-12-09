import re
from fractions import Fraction
from pathlib import Path


def equations(text):
    """Each line gives, per axis, a linear equation {name: coef} = const."""
    eqs = []
    for line in text.strip().splitlines():
        if m := re.fullmatch(r"(\w+) is at (-?\d+),(-?\d+)", line):
            for ax in range(2):
                eqs.append((ax, {m[1]: 1}, Fraction(int(m[2 + ax]))))
        elif m := re.fullmatch(r"(\w+) is ([+-]\d+),([+-]\d+) from (\w+)", line):
            for ax in range(2):
                eqs.append((ax, {m[1]: 1, m[4]: -1}, Fraction(int(m[2 + ax]))))
        elif m := re.fullmatch(r"(\w+) is between (\w+) and (\w+)", line):
            for ax in range(2):
                c = {m[1]: Fraction(2)}
                for n in (m[2], m[3]):
                    c[n] = c.get(n, 0) - 1
                eqs.append((ax, c, Fraction(0)))
        else:
            raise ValueError(line)
    return eqs


def solve_all(text):
    """Gaussian elimination per axis; returns values of uniquely determined names."""
    eqs = equations(text)
    val = {}
    for ax in range(2):
        pivots = {}  # name -> (coef dict, const) with pivot coef 1
        for a, coef, const in eqs:
            if a != ax:
                continue
            coef = {n: Fraction(c) for n, c in coef.items()}
            for p, (pc, pk) in pivots.items():  # reduce by existing pivots
                if coef.get(p):
                    f = coef[p]
                    for n, c in pc.items():
                        coef[n] = coef.get(n, 0) - f * c
                    const -= f * pk
            coef = {n: c for n, c in coef.items() if c}
            if not coef:
                assert const == 0, "inconsistent"
                continue
            p = next(iter(coef))
            f = coef[p]
            coef = {n: c / f for n, c in coef.items()}
            const /= f
            for q, (qc, qk) in list(pivots.items()):  # keep reduced form
                if qc.get(p):
                    g = qc[p]
                    nc = dict(qc)
                    for n, c in coef.items():
                        nc[n] = nc.get(n, 0) - g * c
                    pivots[q] = ({n: c for n, c in nc.items() if c}, qk - g * const)
            pivots[p] = (coef, const)
        for p, (pc, pk) in pivots.items():
            if len(pc) == 1:
                val[(p, ax)] = pk
    return val


def where(text, name):
    val = solve_all(text)
    return f"{val[(name, 0)]},{val[(name, 1)]}"


EX = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B"""
assert where(EX, "SHOVEL") == "10185,13797"

text = (Path(__file__).parents[3] / "inputs/day07/puzzle_input.txt").read_text()
print("Part 1:", where(text, "SHOVEL"))
print("Part 2:", where(text, "X"))
