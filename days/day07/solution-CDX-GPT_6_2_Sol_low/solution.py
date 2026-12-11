from collections import Counter
from fractions import Fraction
from pathlib import Path


def coordinates(text, target):
    # Each instruction gives the same linear equation for both axes.
    pivots = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        name, rule = line.split(" is ")
        row = Counter({name: 1})
        if rule.startswith("at "):
            rhs = tuple(map(Fraction, rule[3:].split(",")))
        elif rule.startswith("between "):
            a, b = rule[8:].split(" and ")
            row[name] += 1
            row[a] -= 1
            row[b] -= 1
            rhs = (Fraction(0), Fraction(0))
        else:
            offset, origin = rule.split(" from ")
            row[origin] -= 1
            rhs = tuple(map(Fraction, offset.split(",")))

        row = {key: Fraction(value) for key, value in row.items() if value}
        while row:
            # Pivot on the target last so a target pivot gives its value directly.
            pivot = min(row, key=lambda key: (key == target, key))
            factor = row[pivot]
            if pivot == target:
                return ",".join(str(value / factor) for value in rhs)
            if pivot not in pivots:
                pivots[pivot] = ({k: v / factor for k, v in row.items()},
                                 tuple(v / factor for v in rhs))
                break
            previous, values = pivots[pivot]
            for key, value in previous.items():
                updated = row.get(key, 0) - factor * value
                if updated:
                    row[key] = updated
                else:
                    row.pop(key, None)
            rhs = tuple(a - factor * b for a, b in zip(rhs, values))
    raise ValueError(f"Could not resolve {target}")


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[3]
    text = (root / "inputs/day07/puzzle_input.txt").read_text()
    print(coordinates(text, "SHOVEL"))
    print(coordinates(text, "X"))
