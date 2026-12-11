from __future__ import annotations

import re
from collections import defaultdict, deque
from fractions import Fraction
from pathlib import Path

AT_RE = re.compile(r"^([A-Z]+) is at (-?\d+),(-?\d+)$")
FROM_RE = re.compile(r"^([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)$")
BETWEEN_RE = re.compile(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$")


def parse_instructions(text: str) -> list[tuple]:
    eqs: list[tuple] = []
    for raw_line in text.strip().splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if m := AT_RE.match(line):
            eqs.append(("at", m.group(1), int(m.group(2)), int(m.group(3))))
        elif m := FROM_RE.match(line):
            eqs.append(("from", m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)))
        elif m := BETWEEN_RE.match(line):
            eqs.append(("between", m.group(1), m.group(2), m.group(3)))
        else:
            raise ValueError(f"Unrecognized instruction: {line}")
    return eqs


def solve_component(eqs: list[tuple], target: str = "SHOVEL") -> tuple[int, int]:
    adj: dict[str, set[str]] = defaultdict(set)
    for eq in eqs:
        if eq[0] == "from":
            _, v, _, _, u = eq
            adj[v].add(u)
            adj[u].add(v)
        elif eq[0] == "between":
            _, z, x, y = eq
            for a in (z, x, y):
                for b in (z, x, y):
                    if a != b:
                        adj[a].add(b)

    comp = {target}
    q = deque([target])
    while q:
        cur = q.popleft()
        for nxt in adj[cur]:
            if nxt not in comp:
                comp.add(nxt)
                q.append(nxt)

    comp_eqs = [eq for eq in eqs if eq[1] in comp]

    # Bidirectional propagation first
    known: dict[str, tuple[Fraction, Fraction]] = {}
    changed = True
    while changed:
        changed = False
        for eq in comp_eqs:
            if eq[0] == "at":
                _, v, x, y = eq
                val = (Fraction(x), Fraction(y))
                if v not in known:
                    known[v] = val
                    changed = True
                elif known[v] != val:
                    raise ValueError(f"Conflict at {v}: {known[v]} vs {val}")
            elif eq[0] == "from":
                _, v, dx, dy, u = eq
                if u in known and v not in known:
                    known[v] = (known[u][0] + dx, known[u][1] + dy)
                    changed = True
                elif v in known and u not in known:
                    known[u] = (known[v][0] - dx, known[v][1] - dy)
                    changed = True
                elif u in known and v in known:
                    if known[v] != (known[u][0] + dx, known[u][1] + dy):
                        raise ValueError(f"Conflict on {eq}")
            elif eq[0] == "between":
                _, z, x, y = eq
                if x in known and y in known and z not in known:
                    known[z] = ((known[x][0] + known[y][0]) / 2, (known[x][1] + known[y][1]) / 2)
                    changed = True
                elif z in known and x in known and y not in known:
                    known[y] = (2 * known[z][0] - known[x][0], 2 * known[z][1] - known[x][1])
                    changed = True
                elif z in known and y in known and x not in known:
                    known[x] = (2 * known[z][0] - known[y][0], 2 * known[z][1] - known[y][1])
                    changed = True
                elif x in known and y in known and z in known:
                    if known[z] != ((known[x][0] + known[y][0]) / 2, (known[x][1] + known[y][1]) / 2):
                        raise ValueError(f"Conflict on {eq}")

    if target in known:
        x_val, y_val = known[target]
        assert x_val.denominator == 1 and y_val.denominator == 1
        return int(x_val), int(y_val)

    # Fallback to exact Gaussian elimination over remaining variables
    vars_list = sorted(comp)
    idx = {v: i for i, v in enumerate(vars_list)}
    n = len(vars_list)

    def solve_dim(dim: int) -> Fraction:
        rows: list[list[Fraction]] = []
        for eq in comp_eqs:
            row = [Fraction(0)] * (n + 1)
            if eq[0] == "at":
                row[idx[eq[1]]] = Fraction(1)
                row[n] = Fraction(eq[2] if dim == 0 else eq[3])
            elif eq[0] == "from":
                row[idx[eq[1]]] += Fraction(1)
                row[idx[eq[4]]] -= Fraction(1)
                row[n] = Fraction(eq[2] if dim == 0 else eq[3])
            elif eq[0] == "between":
                row[idx[eq[1]]] += Fraction(2)
                row[idx[eq[2]]] -= Fraction(1)
                row[idx[eq[3]]] -= Fraction(1)
            rows.append(row)

        r = 0
        pivots: list[tuple[int, int]] = []
        for c in range(n):
            piv = next((i for i in range(r, len(rows)) if rows[i][c] != 0), None)
            if piv is None:
                continue
            rows[r], rows[piv] = rows[piv], rows[r]
            inv = 1 / rows[r][c]
            rows[r] = [v * inv for v in rows[r]]
            for i in range(len(rows)):
                if i != r and rows[i][c] != 0:
                    f = rows[i][c]
                    rows[i] = [rows[i][j] - f * rows[r][j] for j in range(n + 1)]
            pivots.append((r, c))
            r += 1

        if any(all(rows[i][j] == 0 for j in range(n)) and rows[i][n] != 0 for i in range(len(rows))):
            raise ValueError("Inconsistent linear system")

        t_col = idx[target]
        for row_i, col_i in pivots:
            if col_i == t_col and all(rows[row_i][j] == 0 for j in range(n) if j != col_i):
                return rows[row_i][n]
        raise ValueError(f"{target} is underdetermined")

    x_val = solve_dim(0)
    y_val = solve_dim(1)
    assert x_val.denominator == 1 and y_val.denominator == 1
    return int(x_val), int(y_val)


def solve_part1(text: str) -> str:
    eqs = parse_instructions(text)
    x, y = solve_component(eqs, "SHOVEL")
    return f"{x},{y}"


def solve_part2(text: str) -> str:
    eqs = parse_instructions(text)
    x, y = solve_component(eqs, "X")
    return f"{x},{y}"


def test_examples() -> None:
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

    coupled_example = """
A is at 10,20
P is between A and Q
P is between Q and X
"""
    assert solve_part2(coupled_example) == "10,20"


def main() -> None:
    test_examples()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day07" / "puzzle_input.txt"
    puzzle_input = input_path.read_text()
    print(f"Part 1: {solve_part1(puzzle_input)}")
    print(f"Part 2: {solve_part2(puzzle_input)}")


if __name__ == "__main__":
    main()
