from __future__ import annotations

from collections import defaultdict
from fractions import Fraction
from pathlib import Path
import re

AT_RE = re.compile(r"^([A-Z]+) is at (-?\d+),(-?\d+)$")
FROM_RE = re.compile(r"^([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)$")
BETWEEN_RE = re.compile(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$")

Rule = tuple[str, ...]
Point = tuple[Fraction, Fraction]


def parse_input(text: str) -> list[Rule]:
    rules: list[Rule] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if m := AT_RE.match(line):
            rules.append(("at", m.group(1), m.group(2), m.group(3)))
        elif m := FROM_RE.match(line):
            rules.append(("from", m.group(1), m.group(2), m.group(3), m.group(4)))
        elif m := BETWEEN_RE.match(line):
            rules.append(("between", m.group(1), m.group(2), m.group(3)))
        else:
            raise ValueError(f"Unrecognized instruction: {line!r}")
    return rules


def solve_target(rules: list[Rule], target: str) -> Point:
    nodes: set[str] = set()
    for rule in rules:
        kind = rule[0]
        if kind == "at":
            nodes.add(rule[1])
        elif kind == "from":
            nodes.update((rule[1], rule[4]))
        elif kind == "between":
            nodes.update((rule[1], rule[2], rule[3]))

    if target not in nodes:
        raise ValueError(f"Target {target!r} not found in instructions")

    # Place target last so eliminating earlier columns isolates target whenever uniquely determined.
    var_list = [v for v in sorted(nodes) if v != target] + [target]
    idx = {v: i for i, v in enumerate(var_list)}
    target_col = idx[target]

    pivots: dict[int, tuple[dict[int, Fraction], Fraction, Fraction]] = {}

    for rule in rules:
        kind = rule[0]
        coeffs: dict[int, Fraction] = defaultdict(Fraction)
        if kind == "at":
            _, x, cx, cy = rule
            coeffs[idx[x]] += 1
            rx, ry = Fraction(int(cx)), Fraction(int(cy))
        elif kind == "from":
            _, y, dx, dy, x = rule
            coeffs[idx[y]] += 1
            coeffs[idx[x]] -= 1
            rx, ry = Fraction(int(dx)), Fraction(int(dy))
        elif kind == "between":
            _, z, x, y = rule
            coeffs[idx[z]] += 2
            coeffs[idx[x]] -= 1
            coeffs[idx[y]] -= 1
            rx, ry = Fraction(0), Fraction(0)
        else:
            raise ValueError(f"Unexpected rule kind: {kind!r}")

        row = {k: v for k, v in coeffs.items() if v != 0}

        while row:
            c = min(row)
            if c in pivots:
                prow, prx, pry = pivots[c]
                factor = row[c]
                for k, v in prow.items():
                    nv = row.get(k, Fraction(0)) - factor * v
                    if nv == 0:
                        row.pop(k, None)
                    else:
                        row[k] = nv
                rx -= factor * prx
                ry -= factor * pry
            else:
                inv = Fraction(1) / row[c]
                row = {k: v * inv for k, v in row.items()}
                rx *= inv
                ry *= inv
                pivots[c] = (row, rx, ry)
                break
        else:
            if rx != 0 or ry != 0:
                raise ValueError(f"Inconsistent linear system at rule {rule}")

    if target_col not in pivots:
        raise ValueError(f"Coordinates of {target!r} are not uniquely determined")

    trow, trx, try_ = pivots[target_col]
    assert trow == {target_col: Fraction(1)}
    return trx, try_


def format_point(pt: Point) -> str:
    x, y = pt
    if x.denominator != 1 or y.denominator != 1:
        raise ValueError(f"Expected integer coordinates, got {pt}")
    return f"{x.numerator},{y.numerator}"


def solve_part1(text: str) -> str:
    return format_point(solve_target(parse_input(text), "SHOVEL"))


def solve_part2(text: str) -> str:
    return format_point(solve_target(parse_input(text), "X"))


EXAMPLE_PART1 = """\
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""

# Underdetermined system where B, P, and Q have a free parameter, yet X is uniquely determined.
EXAMPLE_UNDERDETERMINED = """\
A is at 10,20
B is between Q and A
P is +3,+5 from B
P is between Q and X
"""


def run_tests() -> None:
    assert solve_part1(EXAMPLE_PART1) == "10185,13797"
    assert solve_part2(EXAMPLE_UNDERDETERMINED) == "16,30"


def main() -> None:
    run_tests()
    repo_root = Path(__file__).resolve().parents[3]
    puzzle_input = (repo_root / "inputs" / "day07" / "puzzle_input.txt").read_text()
    print("Part 1:", solve_part1(puzzle_input))
    print("Part 2:", solve_part2(puzzle_input))


if __name__ == "__main__":
    main()
