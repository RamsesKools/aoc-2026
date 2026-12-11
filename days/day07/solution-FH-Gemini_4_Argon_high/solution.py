from collections import defaultdict
from fractions import Fraction
from functools import cache
from pathlib import Path
import re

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


def parse_instructions(text: str):
    rules = []
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        if m := re.match(r"^([A-Z]+) is at (-?\d+),(-?\d+)$", line):
            name, x, y = m.groups()
            rules.append(("at", name, int(x), int(y)))
        elif m := re.match(r"^([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)$", line):
            name, dx, dy, ref = m.groups()
            rules.append(("from", name, int(dx), int(dy), ref))
        elif m := re.match(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$", line):
            name, ref1, ref2 = m.groups()
            rules.append(("between", name, ref1, ref2))
        else:
            raise ValueError(f"Unrecognized line: {line}")
    return rules


def solve_target(text: str, target: str) -> str:
    rules = parse_instructions(text)
    names_set = set()
    for r in rules:
        for item in r[1:]:
            if isinstance(item, str):
                names_set.add(item)

    names = sorted(names_set)
    idx = {n: i for i, n in enumerate(names)}

    rows = []
    for r in rules:
        if r[0] == "at":
            _, name, x, y = r
            rows.append(({idx[name]: Fraction(1)}, Fraction(x), Fraction(y)))
        elif r[0] == "from":
            _, y_name, dx, dy, x_name = r
            d = {idx[y_name]: Fraction(1)}
            d[idx[x_name]] = d.get(idx[x_name], Fraction(0)) - Fraction(1)
            d = {k: v for k, v in d.items() if v != 0}
            rows.append((d, Fraction(dx), Fraction(dy)))
        elif r[0] == "between":
            _, z_name, x_name, y_name = r
            d = {idx[z_name]: Fraction(2)}
            d[idx[x_name]] = d.get(idx[x_name], Fraction(0)) - Fraction(1)
            d[idx[y_name]] = d.get(idx[y_name], Fraction(0)) - Fraction(1)
            d = {k: v for k, v in d.items() if v != 0}
            rows.append((d, Fraction(0), Fraction(0)))

    pivots = {}
    for d, rx, ry in rows:
        while d:
            c = min(d.keys())
            coeff = d[c]
            if c not in pivots:
                d = {k: v / coeff for k, v in d.items()}
                rx /= coeff
                ry /= coeff
                pivots[c] = (d, rx, ry)
                break
            else:
                pd, prx, pry = pivots[c]
                for k, pv in pd.items():
                    d[k] = d.get(k, Fraction(0)) - coeff * pv
                    if d[k] == 0:
                        del d[k]
                rx -= coeff * prx
                ry -= coeff * pry

    for c in sorted(pivots.keys(), reverse=True):
        d, rx, ry = pivots[c]
        for k in list(d.keys()):
            if k > c and k in pivots:
                coeff = d[k]
                pd, prx, pry = pivots[k]
                for pk, pv in pd.items():
                    d[pk] = d.get(pk, Fraction(0)) - coeff * pv
                    if d[pk] == 0:
                        del d[pk]
                rx -= coeff * prx
                ry -= coeff * pry
        pivots[c] = (d, rx, ry)

    target_col = idx[target]
    d, rx, ry = pivots[target_col]
    assert len(d) == 1 and d[target_col] == 1, f"Target {target} not uniquely determined: {d}"
    assert rx.denominator == 1 and ry.denominator == 1
    return f"{int(rx)},{int(ry)}"


def solve_part1(text: str) -> str:
    return solve_target(text, "SHOVEL")


def solve_part2(text: str) -> str:
    return solve_target(text, "X")


if __name__ == "__main__":
    ex_ans = solve_part1(EXAMPLE)
    assert ex_ans == "10185,13797", f"Expected 10185,13797, got {ex_ans}"

    input_path = Path("inputs/day07/puzzle_input.txt")
    puzzle_text = input_path.read_text()
    print(f"Part 1: {solve_part1(puzzle_text)}")
    print(f"Part 2: {solve_part2(puzzle_text)}")
