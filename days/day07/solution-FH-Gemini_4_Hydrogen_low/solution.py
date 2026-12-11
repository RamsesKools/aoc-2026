import re
from pathlib import Path
import sys

def parse_instructions(text: str) -> dict[str, tuple]:
    rules = {}
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        if m := re.fullmatch(r"([A-Z]+) is at (-?\d+),(-?\d+)", line):
            name, x, y = m.group(1), int(m.group(2)), int(m.group(3))
            rules[name] = ("at", x, y)
        elif m := re.fullmatch(r"([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)", line):
            name, dx, dy, src = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)
            rules[name] = ("from", dx, dy, src)
        elif m := re.fullmatch(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)", line):
            name, a, b = m.group(1), m.group(2), m.group(3)
            rules[name] = ("between", a, b)
        else:
            raise ValueError(f"Unrecognized line: {line}")
    return rules

def resolve(name: str, rules: dict[str, tuple], memo: dict[str, tuple[int, int]]) -> tuple[int, int]:
    if name in memo:
        return memo[name]
    rule = rules[name]
    kind = rule[0]
    if kind == "at":
        res = (rule[1], rule[2])
    elif kind == "from":
        _, dx, dy, src = rule
        sx, sy = resolve(src, rules, memo)
        res = (sx + dx, sy + dy)
    elif kind == "between":
        _, a, b = rule
        ax, ay = resolve(a, rules, memo)
        bx, by = resolve(b, rules, memo)
        assert (ax + bx) % 2 == 0 and (ay + by) % 2 == 0, f"Non-integer midpoint for {name}: {(ax, ay)} and {(bx, by)}"
        res = ((ax + bx) // 2, (ay + by) // 2)
    else:
        raise ValueError(f"Unknown rule kind: {kind}")
    memo[name] = res
    return res

def solve_part1(text: str) -> str:
    rules = parse_instructions(text)
    x, y = resolve("SHOVEL", rules, {})
    return f"{x},{y}"

def test_example():
    example = """
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""
    assert solve_part1(example) == "10185,13797"

if __name__ == "__main__":
    sys.setrecursionlimit(10000)
    test_example()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day07" / "puzzle_input.txt"
    text = input_path.read_text()
    print("Part 1:", solve_part1(text))

from collections import defaultdict
from fractions import Fraction

def parse_equations(text: str) -> list[tuple]:
    eqs = []
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        if m := re.fullmatch(r"([A-Z]+) is at (-?\d+),(-?\d+)", line):
            eqs.append(("at", m.group(1), int(m.group(2)), int(m.group(3))))
        elif m := re.fullmatch(r"([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)", line):
            eqs.append(("from", m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)))
        elif m := re.fullmatch(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)", line):
            eqs.append(("between", m.group(1), m.group(2), m.group(3)))
        else:
            raise ValueError(f"Unrecognized line: {line}")
    return eqs

def solve_for_target(text: str, target: str) -> str:
    eqs = parse_equations(text)
    adj = defaultdict(set)
    for eq in eqs:
        if eq[0] == "from":
            adj[eq[1]].add(eq[4])
            adj[eq[4]].add(eq[1])
        elif eq[0] == "between":
            adj[eq[1]].add(eq[2]); adj[eq[2]].add(eq[1])
            adj[eq[1]].add(eq[3]); adj[eq[3]].add(eq[1])
            adj[eq[2]].add(eq[3]); adj[eq[3]].add(eq[2])

    comp = set()
    q = [target]
    while q:
        u = q.pop()
        if u in comp:
            continue
        comp.add(u)
        for v in adj[u]:
            if v not in comp:
                q.append(v)

    comp_eqs = [eq for eq in eqs if eq[1] in comp]
    vars_list = sorted(comp)
    var_idx = {v: i for i, v in enumerate(vars_list)}
    n = len(vars_list)
    t_idx = var_idx[target]

    def solve_dim(dim: int) -> int:
        rows = []
        for eq in comp_eqs:
            row = [Fraction(0)] * (n + 1)
            if eq[0] == "at":
                row[var_idx[eq[1]]] = Fraction(1)
                row[n] = Fraction(eq[2] if dim == 0 else eq[3])
            elif eq[0] == "from":
                row[var_idx[eq[1]]] = Fraction(1)
                row[var_idx[eq[4]]] = Fraction(-1)
                row[n] = Fraction(eq[2] if dim == 0 else eq[3])
            elif eq[0] == "between":
                row[var_idx[eq[1]]] = Fraction(2)
                row[var_idx[eq[2]]] = Fraction(-1)
                row[var_idx[eq[3]]] = Fraction(-1)
                row[n] = Fraction(0)
            rows.append(row)

        r = 0
        pivots = {}
        for c in range(n):
            piv = None
            for i in range(r, len(rows)):
                if rows[i][c] != 0:
                    piv = i
                    break
            if piv is None:
                continue
            rows[r], rows[piv] = rows[piv], rows[r]
            scale = rows[r][c]
            rows[r] = [v / scale for v in rows[r]]
            for i in range(len(rows)):
                if i != r and rows[i][c] != 0:
                    factor = rows[i][c]
                    rows[i] = [rows[i][j] - factor * rows[r][j] for j in range(n + 1)]
            pivots[c] = r
            r += 1

        row = rows[pivots[t_idx]]
        assert all(row[j] == 0 for j in range(n) if j != t_idx)
        assert row[n].denominator == 1
        return row[n].numerator

    return f"{solve_dim(0)},{solve_dim(1)}"

if __name__ == "__main__":
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day07" / "puzzle_input.txt"
    text = input_path.read_text()
    print("Part 2:", solve_for_target(text, "X"))
