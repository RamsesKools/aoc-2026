import re
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

PAT_AT = re.compile(r"^([A-Z]+) is at (-?\d+),(-?\d+)$")
PAT_OFFSET = re.compile(r"^([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)$")
PAT_BETWEEN = re.compile(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$")


def parse_equations(text: str):
    eqs = []
    for raw_line in text.strip().splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if m := PAT_AT.match(line):
            eqs.append(("at", m.group(1), int(m.group(2)), int(m.group(3))))
        elif m := PAT_OFFSET.match(line):
            eqs.append(("offset", m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)))
        elif m := PAT_BETWEEN.match(line):
            eqs.append(("between", m.group(1), m.group(2), m.group(3)))
        else:
            raise ValueError(f"Unrecognized line: {line!r}")
    return eqs


def solve_target(text: str, target: str) -> str:
    eqs = parse_equations(text)
    adj = defaultdict(list)
    eq_nodes = []
    for i, eq in enumerate(eqs):
        if eq[0] == "at":
            nodes = [eq[1]]
        elif eq[0] == "offset":
            nodes = [eq[1], eq[4]]
        else:
            nodes = [eq[1], eq[2], eq[3]]
        eq_nodes.append(nodes)
        for u in nodes:
            adj[u].append(i)

    # Restrict to the connected component containing the target
    vis_nodes = {target}
    vis_eqs = set()
    stack = [target]
    while stack:
        u = stack.pop()
        for ei in adj[u]:
            if ei in vis_eqs:
                continue
            vis_eqs.add(ei)
            for v in eq_nodes[ei]:
                if v not in vis_nodes:
                    vis_nodes.add(v)
                    stack.append(v)

    node_list = sorted(vis_nodes)
    idx = {u: k for k, u in enumerate(node_list)}

    pivots: dict[int, tuple[dict[int, Fraction], Fraction, Fraction]] = {}
    for ei in sorted(vis_eqs):
        eq = eqs[ei]
        if eq[0] == "at":
            _, a, x, y = eq
            c: dict[int, Fraction] = {idx[a]: Fraction(1)}
            rx, ry = Fraction(x), Fraction(y)
        elif eq[0] == "offset":
            _, y_n, dx, dy, x_n = eq
            c = {idx[y_n]: Fraction(1), idx[x_n]: Fraction(-1)}
            rx, ry = Fraction(dx), Fraction(dy)
        else:
            _, z, a, b = eq
            c_acc: dict[int, Fraction] = defaultdict(Fraction)
            c_acc[idx[z]] += 2
            c_acc[idx[a]] -= 1
            c_acc[idx[b]] -= 1
            c = {k: v for k, v in c_acc.items() if v != 0}
            rx, ry = Fraction(0), Fraction(0)

        while c:
            col = min(c.keys())
            if col not in pivots:
                fac = c[col]
                c = {k: v / fac for k, v in c.items()}
                rx /= fac
                ry /= fac
                pivots[col] = (c, rx, ry)
                break
            pc, prx, pry = pivots[col]
            fac = c[col]
            for k, v in pc.items():
                nv = c.get(k, Fraction(0)) - fac * v
                if nv == 0:
                    c.pop(k, None)
                else:
                    c[k] = nv
            rx -= fac * prx
            ry -= fac * pry
        else:
            assert rx == 0 and ry == 0, f"Inconsistent system at eq {eq}"

    # Back-substitute to RREF
    for col in sorted(pivots.keys(), reverse=True):
        c, rx, ry = pivots[col]
        while True:
            elim = [k for k in c if k != col and k in pivots]
            if not elim:
                break
            other_col = min(elim)
            pc, prx, pry = pivots[other_col]
            fac = c[other_col]
            for k, v in pc.items():
                nv = c.get(k, Fraction(0)) - fac * v
                if nv == 0:
                    c.pop(k, None)
                else:
                    c[k] = nv
            rx -= fac * prx
            ry -= fac * pry
        pivots[col] = (c, rx, ry)

    t_col = idx[target]
    assert t_col in pivots, f"Target {target} is underdetermined"
    c, rx, ry = pivots[t_col]
    assert len(c) == 1 and c[t_col] == 1, f"Target {target} depends on free variables: {c}"
    assert rx.denominator == 1 and ry.denominator == 1, f"Non-integer result for {target}: {(rx, ry)}"
    return f"{rx.numerator},{ry.numerator}"


def solve_part1(text: str) -> str:
    return solve_target(text, "SHOVEL")


def solve_part2(text: str) -> str:
    return solve_target(text, "X")


def main():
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
    ex_ans = solve_part1(example)
    assert ex_ans == "10185,13797", f"Example failed: got {ex_ans}"
    print(f"Example Part 1: {ex_ans}")

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day07" / "puzzle_input.txt"
    puzzle_text = input_path.read_text()
    ans1 = solve_part1(puzzle_text)
    ans2 = solve_part2(puzzle_text)
    print(f"Part 1: {ans1}")
    print(f"Part 2: {ans2}")


if __name__ == "__main__":
    main()
