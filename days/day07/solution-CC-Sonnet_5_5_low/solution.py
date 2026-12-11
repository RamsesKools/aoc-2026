import re
from fractions import Fraction
from pathlib import Path


def parse(text):
    """Each line becomes a linear equation: sum(coef * location) == (dx, dy)."""
    eqs = []
    for line in text.split("\n"):
        if not line.strip():
            continue
        if m := re.fullmatch(r"([A-Z]+) is at (-?\d+),(-?\d+)", line):
            eqs.append(([(m[1], 1)], (int(m[2]), int(m[3]))))
        elif m := re.fullmatch(r"([A-Z]+) is ([+-]\d+),([+-]\d+) from ([A-Z]+)", line):
            eqs.append(([(m[1], 1), (m[4], -1)], (int(m[2]), int(m[3]))))
        elif m := re.fullmatch(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)", line):
            eqs.append(([(m[1], 2), (m[2], -1), (m[3], -1)], (0, 0)))
        else:
            raise ValueError(line)
    return eqs


def solve(eqs):
    """Propagate any equation with a single unknown, then check them all."""
    known = {}
    changed = True
    while changed:
        changed = False
        for terms, rhs in eqs:
            coefs = {}
            for name, c in terms:
                coefs[name] = coefs.get(name, 0) + c
            unknown = [n for n, c in coefs.items() if c and n not in known]
            if len(unknown) != 1:
                continue
            u = unknown[0]
            known[u] = tuple(
                Fraction(rhs[i] - sum(c * known[n][i] for n, c in coefs.items() if c and n != u), coefs[u])
                for i in range(2)
            )
            changed = True
    bad = [
        (terms, rhs)
        for terms, rhs in eqs
        if all(n in known for n, _ in terms)
        and any(sum(c * known[n][i] for n, c in terms) != rhs[i] for i in range(2))
    ]
    return known, bad


EXAMPLE = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B"""

if __name__ == "__main__":
    assert solve(parse(EXAMPLE))[0]["SHOVEL"] == (10185, 13797)
    eqs = parse(Path("inputs/day07/puzzle_input.txt").read_text())
    known, bad = solve(eqs)
    names = {n for t, _ in eqs for n, _ in t}
    print(f"equations={len(eqs)} names={len(names)} solved={len(known)} inconsistent={len(bad)}")
    x, y = known["SHOVEL"]
    print(f"Part 1: {x},{y}")
