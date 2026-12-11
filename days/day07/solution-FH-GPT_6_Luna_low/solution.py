import re
from fractions import Fraction
from pathlib import Path

INPUT = Path(__file__).resolve().parents[3] / "inputs/day07/puzzle_input.txt"


def solve(lines):
    rules = []
    names = set()
    for line in lines:
        m = re.fullmatch(r"(\w+) is at (-?\d+),(-?\d+)", line)
        if m:
            name, x, y = m.groups()
            names.add(name)
            rules.append(("at", name, (int(x), int(y))))
            continue
        m = re.fullmatch(r"(\w+) is ([+-]\d+),([+-]\d+) from (\w+)", line)
        if m:
            name, dx, dy, base = m.groups()
            names.update((name, base))
            rules.append(("offset", name, base, (int(dx), int(dy))))
            continue
        m = re.fullmatch(r"(\w+) is between (\w+) and (\w+)", line)
        if m:
            name, first, second = m.groups()
            names.update((name, first, second))
            rules.append(("midpoint", name, first, second))

    index = {name: i for i, name in enumerate(sorted(names))}
    n = len(index)
    equations = [[], []]
    for rule in rules:
        for axis in range(2):
            row = {}
            rhs = 0
            if rule[0] == "at":
                _, name, point = rule
                row[index[name]] = 1
                rhs = point[axis]
            elif rule[0] == "offset":
                _, name, base, delta = rule
                row[index[name]] = 1
                row[index[base]] = row.get(index[base], 0) - 1
                rhs = delta[axis]
            else:
                _, name, first, second = rule
                row[index[name]] = 2
                row[index[first]] = row.get(index[first], 0) - 1
                row[index[second]] = row.get(index[second], 0) - 1
            row = {k: v for k, v in row.items() if v}
            equations[axis].append([row, rhs])

    answers = []
    for rows in equations:
        # Sparse exact Gaussian elimination. Retain free variables so a result
        # is reported only when the input constraints determine it uniquely.
        pivots = {}
        for row, rhs in rows:
            while row:
                col = min(row)
                if col not in pivots:
                    factor = row[col]
                    row = {k: Fraction(v, factor) for k, v in row.items()}
                    rhs = Fraction(rhs, factor)
                    pivots[col] = (row, rhs)
                    break
                prow, prhs = pivots[col]
                factor = row[col]
                for k, v in prow.items():
                    row[k] = row.get(k, 0) - factor * v
                    if row[k] == 0:
                        del row[k]
                rhs -= factor * prhs
            if not row and rhs != 0:
                raise ValueError("Inconsistent location instructions")
        # Eliminate every pivot from all other rows, leaving free-variable
        # coefficients visible in each pivot equation.
        for col in sorted(pivots, reverse=True):
            prow, prhs = pivots[col]
            for other, (row, rhs) in list(pivots.items()):
                if other == col or col not in row:
                    continue
                factor = row[col]
                for k, value in prow.items():
                    row[k] = row.get(k, 0) - factor * value
                    if row[k] == 0:
                        del row[k]
                rhs -= factor * prhs
                pivots[other] = (row, rhs)
        target = index["X"]
        if target not in pivots:
            raise ValueError("X is not uniquely determined")
        row, value = pivots[target]
        if any(col not in pivots for col in row if col != target):
            raise ValueError("X is not uniquely determined")
        answers.append(value)
    if any(value.denominator != 1 for value in answers):
        raise ValueError("X has non-integral coordinates")
    return tuple(int(value) for value in answers)


if __name__ == "__main__":
    print(*solve(INPUT.read_text().splitlines()), sep=",")
