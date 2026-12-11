import re
import sys
from fractions import Fraction
from pathlib import Path


PATTERNS = (
    (re.compile(r"^(\w+) is at ([+-]?\d+),([+-]?\d+)$"), "at"),
    (re.compile(r"^(\w+) is ([+-]?\d+),([+-]?\d+) from (\w+)$"), "offset"),
    (re.compile(r"^(\w+) is between (\w+) and (\w+)$"), "midpoint"),
)


def parse(text):
    rules = []
    for line in text.splitlines():
        for pattern, kind in PATTERNS:
            match = pattern.fullmatch(line.strip())
            if not match:
                continue
            values = match.groups()
            if kind == "at":
                name, x, y = values
                rules.append((kind, name, (int(x), int(y))))
            elif kind == "offset":
                name, dx, dy, base = values
                rules.append((kind, name, int(dx), int(dy), base))
            else:
                name, left, right = values
                rules.append((kind, name, left, right))
            break
        else:
            if line.strip():
                raise ValueError(f"Unrecognized instruction: {line}")
    return rules


def solve(text, target="X"):
    rules = parse(text)
    locations = {}

    def assign(name, point):
        if name in locations:
            return False
        locations[name] = point
        return True

    while target not in locations:
        changed = False
        for rule in rules:
            kind = rule[0]
            if kind == "at":
                _, name, point = rule
                changed |= assign(name, point)
            elif kind == "offset":
                _, name, dx, dy, base = rule
                if base in locations:
                    x, y = locations[base]
                    changed |= assign(name, (x + dx, y + dy))
                if name in locations:
                    x, y = locations[name]
                    changed |= assign(base, (x - dx, y - dy))
            else:
                _, name, left, right = rule
                known = [key in locations for key in (name, left, right)]
                if known[1] and known[2]:
                    a, b = locations[left], locations[right]
                    changed |= assign(name, ((a[0] + b[0]) * Fraction(1, 2), (a[1] + b[1]) * Fraction(1, 2)))
                if known[0] and known[2]:
                    a, b = locations[name], locations[right]
                    changed |= assign(left, (2 * a[0] - b[0], 2 * a[1] - b[1]))
                if known[0] and known[1]:
                    a, b = locations[name], locations[left]
                    changed |= assign(right, (2 * a[0] - b[0], 2 * a[1] - b[1]))
        if not changed:
            break
    if target in locations:
        return locations[target]

    # Fall back to simultaneous equations when propagation reaches a cycle.
    names = sorted({part for rule in rules for part in (
        (rule[1],) if rule[0] == "at" else
        (rule[1], rule[4]) if rule[0] == "offset" else
        (rule[1], rule[2], rule[3])
    )})
    indexes = {name: i for i, name in enumerate(names)}
    pivots = {}

    def add_equation(coeffs, values):
        row = {i: Fraction(v) for i, v in coeffs.items() if v}
        row[len(names)] = Fraction(values[0])
        row[len(names) + 1] = Fraction(values[1])
        while True:
            lead = min((i for i in row if i < len(names)), default=None)
            if lead is None:
                if row.get(len(names), 0) or row.get(len(names) + 1, 0):
                    raise ValueError("Inconsistent location instructions")
                return
            if lead not in pivots:
                scale = row[lead]
                row = {i: v / scale for i, v in row.items()}
                for other in pivots.values():
                    factor = other.get(lead, 0)
                    if factor:
                        for i, v in row.items():
                            other[i] = other.get(i, 0) - factor * v
                            if not other[i]:
                                del other[i]
                pivots[lead] = row
                return
            factor = row[lead]
            for i, v in pivots[lead].items():
                row[i] = row.get(i, 0) - factor * v
                if not row[i]:
                    del row[i]

    for rule in rules:
        kind = rule[0]
        if kind == "at":
            _, name, point = rule
            add_equation({indexes[name]: 1}, point)
        elif kind == "offset":
            _, name, dx, dy, base = rule
            add_equation({indexes[name]: 1, indexes[base]: -1}, (dx, dy))
        else:
            _, name, left, right = rule
            add_equation({indexes[name]: 2, indexes[left]: -1, indexes[right]: -1}, (0, 0))

    target_index = indexes[target]
    row = pivots.get(target_index)
    free_columns = set(range(len(names))) - pivots.keys()
    if row is None or any(column in free_columns for column in row if column < len(names)):
        raise ValueError(f"Could not uniquely determine {target}")
    result = []
    for axis in range(2):
        rhs_index = len(names) + axis
        value = pivots[target_index].get(rhs_index)
        if value is None:
            # Equations were initially accumulated with one RHS; see below.
            raise ValueError("Internal coordinate solve error")
        result.append(value)
    return tuple(result)


if __name__ == "__main__":
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("inputs/day07/puzzle_input.txt")
    target = sys.argv[2] if len(sys.argv) > 2 else "X"
    x, y = solve(input_path.read_text(), target)
    print(f"{x},{y}")
