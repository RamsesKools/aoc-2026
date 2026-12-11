from fractions import Fraction
from pathlib import Path
import re
import sys


ABSOLUTE = re.compile(r"([A-Z]+) is at ([+-]?\d+),([+-]?\d+)")
OFFSET = re.compile(r"([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)")
BETWEEN = re.compile(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)")


def location(text: str, target: str) -> tuple[Fraction, Fraction]:
    # Both coordinates have the same coefficients. Put the target last so
    # its pivot gives its coordinates even if unrelated locations are free.
    basis = {}

    def add_coefficient(row, name, amount):
        row[name] = row.get(name, Fraction(0)) + amount
        if not row[name]:
            del row[name]

    for line in text.splitlines():
        if match := ABSOLUTE.fullmatch(line):
            name, x, y = match.groups()
            row = {name: Fraction(1)}
            rhs = (Fraction(x), Fraction(y))
        elif match := OFFSET.fullmatch(line):
            name, x, y, origin = match.groups()
            row = {name: Fraction(1)}
            add_coefficient(row, origin, -1)
            rhs = (Fraction(x), Fraction(y))
        elif match := BETWEEN.fullmatch(line):
            name, first, second = match.groups()
            row = {name: Fraction(2)}
            add_coefficient(row, first, -1)
            add_coefficient(row, second, -1)
            rhs = (Fraction(0), Fraction(0))
        else:
            raise ValueError(f"Invalid instruction: {line!r}")

        while row:
            pivot = min(row, key=lambda name: (name == target, name))
            factor = row[pivot]
            if pivot not in basis:
                row = {name: value / factor for name, value in row.items()}
                basis[pivot] = (row, (rhs[0] / factor, rhs[1] / factor))
                break

            pivot_row, pivot_rhs = basis[pivot]
            for name, value in pivot_row.items():
                add_coefficient(row, name, -factor * value)
            rhs = (rhs[0] - factor * pivot_rhs[0], rhs[1] - factor * pivot_rhs[1])
        else:
            if rhs != (0, 0):
                raise ValueError(f"Conflicting instruction: {line}")

    if target not in basis:
        raise ValueError(f"Could not determine {target} location")
    return basis[target][1]


def main() -> None:
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("inputs/day07/puzzle_input.txt")
    text = input_path.read_text()
    for part, target in enumerate(("SHOVEL", "X"), start=1):
        x, y = location(text, target)
        print(f"Part {part}: {x},{y}")


if __name__ == "__main__":
    main()
