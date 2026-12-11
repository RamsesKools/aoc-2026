"""Solve the location instructions as exact linear equations."""

from collections import defaultdict
from fractions import Fraction
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[3]
DEFAULT_INPUT = ROOT / "inputs/day07/puzzle_input.txt"


def parse(text):
    instructions = []
    for line in text.splitlines():
        if not line.strip():
            continue
        if match := re.fullmatch(r"([A-Z]+) is at ([+-]?\d+),([+-]?\d+)", line):
            name, x, y = match.groups()
            instructions.append(("at", name, (Fraction(x), Fraction(y))))
        elif match := re.fullmatch(
            r"([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)", line
        ):
            name, x, y, source = match.groups()
            instructions.append(("from", name, source, (Fraction(x), Fraction(y))))
        elif match := re.fullmatch(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)", line):
            name, a, b = match.groups()
            instructions.append(("between", name, a, b))
        else:
            raise ValueError(f"Invalid instruction: {line!r}")
    return instructions


def equations(text):
    """Return sparse equations, with one coefficient map shared by x and y."""
    rows = []
    for instruction in parse(text):
        coeff = defaultdict(int)
        match instruction:
            case ("at", name, coordinates):
                coeff[name] += 1
                rhs = coordinates
            case ("from", name, source, offset):
                coeff[name] += 1
                coeff[source] -= 1
                rhs = offset
            case ("between", name, a, b):
                coeff[name] += 2
                coeff[a] -= 1
                coeff[b] -= 1
                rhs = (Fraction(0), Fraction(0))
        rows.append(({k: Fraction(v) for k, v in coeff.items() if v}, rhs))
    return rows


def locate(text, target="SHOVEL"):
    """Eliminate other locations; require a unique coordinate for target.

    Equations may define the same location more than once, and can involve
    cycles or unnamed intermediate locations. Free variables are fine as long
    as the target itself is fixed by the system.
    """
    rows = equations(text)
    while True:
        for coeff, rhs in rows:
            if not coeff and rhs != (0, 0):
                raise ValueError("Inconsistent location instructions")
        rows = [row for row in rows if row[0]]

        occurrences = defaultdict(list)
        for i, (coeff, _) in enumerate(rows):
            for name in coeff:
                if name != target:
                    occurrences[name].append(i)
        if not occurrences:
            break

        # Favor pivots that produce little fill-in in the sparse equations.
        name = min(
            occurrences,
            key=lambda n: (len(occurrences[n]) - 1)
            * (min(len(rows[i][0]) for i in occurrences[n]) - 1),
        )
        pivot_index = min(occurrences[name], key=lambda i: len(rows[i][0]))
        pivot, pivot_rhs = rows[pivot_index]
        divisor = pivot[name]
        pivot = {k: v / divisor for k, v in pivot.items() if k != name}
        pivot_rhs = tuple(v / divisor for v in pivot_rhs)

        for i in occurrences[name]:
            if i == pivot_index:
                continue
            coeff, rhs = rows[i]
            factor = coeff.pop(name)
            for k, value in pivot.items():
                coeff[k] = coeff.get(k, 0) - factor * value
                if not coeff[k]:
                    del coeff[k]
            rows[i] = (coeff, tuple(a - factor * b for a, b in zip(rhs, pivot_rhs)))
        rows.pop(pivot_index)

    if not rows:
        raise ValueError(f"Could not determine location {target}")
    solutions = [tuple(v / coeff[target] for v in rhs) for coeff, rhs in rows]
    if any(value != solutions[0] for value in solutions[1:]):
        raise ValueError("Inconsistent location instructions")
    return solutions[0]


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_INPUT
    text = path.read_text()
    for target in ("SHOVEL", "X"):
        x, y = locate(text, target)
        print(f"{target}: {x},{y}")


if __name__ == "__main__":
    main()
