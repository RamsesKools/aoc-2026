from fractions import Fraction
from pathlib import Path
import re

AT_RE = re.compile(r"^([A-Z]+) is at (-?\d+),(-?\d+)$")
OFFSET_RE = re.compile(r"^([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)$")
BETWEEN_RE = re.compile(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$")


def parse_instructions(text: str) -> list[tuple]:
    rules: list[tuple] = []
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        if m := AT_RE.match(line):
            name, x, y = m.group(1), int(m.group(2)), int(m.group(3))
            rules.append(("at", name, Fraction(x), Fraction(y)))
        elif m := OFFSET_RE.match(line):
            name, dx, dy, ref = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)
            rules.append(("offset", name, Fraction(dx), Fraction(dy), ref))
        elif m := BETWEEN_RE.match(line):
            name, a, b = m.group(1), m.group(2), m.group(3)
            rules.append(("between", name, a, b))
        else:
            raise ValueError(f"Unrecognized line: {line}")
    return rules


def solve_linear_for_target(rules: list[tuple], known: dict[str, tuple[Fraction, Fraction]], target: str) -> tuple[Fraction, Fraction]:
    if target in known:
        return known[target]

    # Collect connected component of target among unresolved rules
    adj: dict[str, list[int]] = {}
    rule_vars: list[set[str]] = []
    for idx, rule in enumerate(rules):
        kind = rule[0]
        if kind == "at":
            vs = {rule[1]}
        elif kind == "offset":
            vs = {rule[1], rule[4]}
        else:
            vs = {rule[1], rule[2], rule[3]}
        unknown_vs = {v for v in vs if v not in known}
        rule_vars.append(unknown_vs)
        for v in unknown_vs:
            adj.setdefault(v, []).append(idx)

    comp_vars: set[str] = {target}
    comp_rules: set[int] = set()
    stack = [target]
    while stack:
        v = stack.pop()
        for ridx in adj.get(v, []):
            if ridx not in comp_rules:
                comp_rules.add(ridx)
                for u in rule_vars[ridx]:
                    if u not in comp_vars:
                        comp_vars.add(u)
                        stack.append(u)

    var_list = sorted(comp_vars)
    var_idx = {v: i for i, v in enumerate(var_list)}
    n = len(var_list)

    # Build augmented matrix [A | bx | by]
    rows: list[list[Fraction]] = []
    for ridx in sorted(comp_rules):
        rule = rules[ridx]
        kind = rule[0]
        row = [Fraction(0)] * (n + 2)
        if kind == "at":
            _, name, x, y = rule
            row[var_idx[name]] += 1
            row[n] += x
            row[n + 1] += y
        elif kind == "offset":
            # y_name - x_name = (dx, dy)
            _, y_name, dx, dy, x_name = rule
            row[n] += dx
            row[n + 1] += dy
            if y_name in known:
                row[n] -= known[y_name][0]
                row[n + 1] -= known[y_name][1]
            else:
                row[var_idx[y_name]] += 1
            if x_name in known:
                row[n] += known[x_name][0]
                row[n + 1] += known[x_name][1]
            else:
                row[var_idx[x_name]] -= 1
        elif kind == "between":
            # 2*z - a - b = 0
            _, z, a, b = rule
            for name, coeff in ((z, Fraction(2)), (a, Fraction(-1)), (b, Fraction(-1))):
                if name in known:
                    row[n] -= coeff * known[name][0]
                    row[n + 1] -= coeff * known[name][1]
                else:
                    row[var_idx[name]] += coeff
        rows.append(row)

    # RREF
    r = 0
    num_rows = len(rows)
    pivot_row_for_col: dict[int, int] = {}
    for c in range(n):
        pivot = None
        for i in range(r, num_rows):
            if rows[i][c] != 0:
                pivot = i
                break
        if pivot is None:
            continue
        rows[r], rows[pivot] = rows[pivot], rows[r]
        pv = rows[r][c]
        rows[r] = [val / pv for val in rows[r]]
        for i in range(num_rows):
            if i != r and rows[i][c] != 0:
                factor = rows[i][c]
                rows[i] = [rows[i][j] - factor * rows[r][j] for j in range(n + 2)]
        pivot_row_for_col[c] = r
        r += 1

    # Verify consistency of zero rows
    for i in range(r, num_rows):
        assert rows[i][n] == 0 and rows[i][n + 1] == 0, "Inconsistent linear system"

    tc = var_idx[target]
    assert tc in pivot_row_for_col, f"{target} is not a pivot variable (underdetermined)"
    tr = pivot_row_for_col[tc]
    # Ensure no other variable has non-zero coefficient in target's row
    for c in range(n):
        if c != tc:
            assert rows[tr][c] == 0, f"{target} depends on free variable {var_list[c]}"
    return rows[tr][n], rows[tr][n + 1]


def solve_target(text: str, target: str) -> str:
    rules = parse_instructions(text)
    known: dict[str, tuple[Fraction, Fraction]] = {}

    def set_val(name: str, val: tuple[Fraction, Fraction]) -> bool:
        if name in known:
            assert known[name] == val, f"Inconsistent value for {name}: {known[name]} vs {val}"
            return False
        known[name] = val
        return True

    changed = True
    while changed:
        changed = False
        for rule in rules:
            kind = rule[0]
            if kind == "at":
                _, name, x, y = rule
                if set_val(name, (x, y)):
                    changed = True
            elif kind == "offset":
                _, y_name, dx, dy, x_name = rule
                if x_name in known:
                    xx, xy = known[x_name]
                    if set_val(y_name, (xx + dx, xy + dy)):
                        changed = True
                elif y_name in known:
                    yx, yy = known[y_name]
                    if set_val(x_name, (yx - dx, yy - dy)):
                        changed = True
            elif kind == "between":
                _, z, a, b = rule
                if a in known and b in known:
                    ax, ay = known[a]
                    bx, by = known[b]
                    if set_val(z, ((ax + bx) / 2, (ay + by) / 2)):
                        changed = True
                elif z in known and a in known:
                    zx, zy = known[z]
                    ax, ay = known[a]
                    if set_val(b, (2 * zx - ax, 2 * zy - ay)):
                        changed = True
                elif z in known and b in known:
                    zx, zy = known[z]
                    bx, by = known[b]
                    if set_val(a, (2 * zx - bx, 2 * zy - by)):
                        changed = True

    x, y = solve_linear_for_target(rules, known, target)
    assert x.denominator == 1 and y.denominator == 1, f"Non-integer coordinates: {x}, {y}"
    return f"{x.numerator},{y.numerator}"


def solve_part1(text: str) -> str:
    return solve_target(text, "SHOVEL")


def solve_part2(text: str) -> str:
    return solve_target(text, "X")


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


def main() -> None:
    ex_p1 = solve_part1(EXAMPLE)
    assert ex_p1 == "10185,13797", f"Example failed: {ex_p1}"

    input_path = Path("inputs/day07/puzzle_input.txt")
    text = input_path.read_text()
    print("Part 1:", solve_part1(text))
    print("Part 2:", solve_part2(text))


if __name__ == "__main__":
    main()
