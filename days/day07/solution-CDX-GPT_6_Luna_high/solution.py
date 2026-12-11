from __future__ import annotations

import re
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path


Coord = tuple[Fraction, Fraction]


@dataclass(frozen=True)
class Constraint:
    terms: tuple[tuple[str, int], ...]
    result: Coord
    line_number: int


AT = re.compile(r"^([A-Z]+) is at (-?\d+),(-?\d+)$")
OFFSET = re.compile(r"^([A-Z]+) is ([+-]\d+),([+-]\d+) from ([A-Z]+)$")
BETWEEN = re.compile(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$")


def parse(text: str) -> list[Constraint]:
    constraints = []
    for line_number, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line:
            continue

        if match := AT.fullmatch(line):
            name, x, y = match.groups()
            terms = {name: 1}
            result = (Fraction(int(x)), Fraction(int(y)))
        elif match := OFFSET.fullmatch(line):
            name, dx, dy, origin = match.groups()
            terms = {name: 1, origin: -1}
            result = (Fraction(int(dx)), Fraction(int(dy)))
        elif match := BETWEEN.fullmatch(line):
            name, first, second = match.groups()
            terms = {name: 2, first: -1, second: -1}
            result = (Fraction(0), Fraction(0))
        else:
            raise ValueError(f"Cannot parse line {line_number}: {line}")

        # Combining coefficients also handles a name appearing more than once
        # in a relationship.
        combined = tuple((key, value) for key, value in terms.items() if value)
        constraints.append(Constraint(combined, result, line_number))
    return constraints


def solve(text: str, target: str = "SHOVEL") -> Coord:
    constraints = parse(text)
    locations: dict[str, Coord] = {}

    changed = True
    while changed:
        changed = False
        for constraint in constraints:
            unknown = [
                (name, coefficient)
                for name, coefficient in constraint.terms
                if name not in locations
            ]

            if len(unknown) == 1:
                missing_name, missing_coefficient = unknown[0]
                values = []
                for axis in range(2):
                    known_total = sum(
                        coefficient * locations[name][axis]
                        for name, coefficient in constraint.terms
                        if name in locations
                    )
                    values.append(
                        (constraint.result[axis] - known_total)
                        / missing_coefficient
                    )
                locations[missing_name] = (values[0], values[1])
                changed = True
            elif not unknown:
                actual = tuple(
                    sum(
                        coefficient * locations[name][axis]
                        for name, coefficient in constraint.terms
                    )
                    for axis in range(2)
                )
                if actual != constraint.result:
                    raise ValueError(
                        f"Inconsistent instruction on line "
                        f"{constraint.line_number}"
                    )

    if target in locations:
        return locations[target]

    # Some coordinates can only be found by combining multiple instructions.
    # Keep the remaining system sparse and reduce only the component connected
    # to the requested location.
    residual = []
    for constraint in constraints:
        terms = {
            name: Fraction(coefficient)
            for name, coefficient in constraint.terms
            if name not in locations and coefficient
        }
        if not terms:
            continue
        result = tuple(
            constraint.result[axis]
            - sum(
                coefficient * locations[name][axis]
                for name, coefficient in constraint.terms
                if name in locations
            )
            for axis in range(2)
        )
        residual.append((terms, result))

    component = {target}
    changed = True
    while changed:
        changed = False
        for terms, _ in residual:
            if component.intersection(terms):
                expanded = component | terms.keys()
                if expanded != component:
                    component = expanded
                    changed = True

    rows = [
        [dict(terms), result]
        for terms, result in residual
        if component.intersection(terms)
    ]
    columns = sorted(component)
    pivot_rows: dict[str, list] = {}
    pivot_row = 0

    for column in columns:
        candidate = next(
            (
                index
                for index in range(pivot_row, len(rows))
                if rows[index][0].get(column, 0)
            ),
            None,
        )
        if candidate is None:
            continue
        rows[pivot_row], rows[candidate] = rows[candidate], rows[pivot_row]

        terms, result = rows[pivot_row]
        scale = terms[column]
        terms = {name: value / scale for name, value in terms.items()}
        result = (result[0] / scale, result[1] / scale)
        rows[pivot_row] = [terms, result]

        for index, row in enumerate(rows):
            if index == pivot_row:
                continue
            row_terms, row_result = row
            factor = row_terms.get(column, 0)
            if not factor:
                continue
            for name, value in terms.items():
                updated = row_terms.get(name, Fraction(0)) - factor * value
                if updated:
                    row_terms[name] = updated
                else:
                    row_terms.pop(name, None)
            row[1] = (
                row_result[0] - factor * result[0],
                row_result[1] - factor * result[1],
            )

        pivot_rows[column] = rows[pivot_row]
        pivot_row += 1

    for terms, result in rows:
        if not terms and result != (0, 0):
            raise ValueError("Inconsistent coordinate instructions")

    if target not in pivot_rows:
        raise ValueError(f"Could not determine the location of {target}")
    target_terms, result = pivot_rows[target]
    if any(name not in pivot_rows for name in target_terms):
        raise ValueError(f"The location of {target} is not uniquely determined")
    return result


def format_coordinate(value: Fraction) -> str:
    if value.denominator == 1:
        return str(value.numerator)
    return f"{value.numerator}/{value.denominator}"


def main() -> None:
    input_path = (
        Path(__file__).resolve().parents[3]
        / "inputs"
        / "day07"
        / "puzzle_input.txt"
    )
    x, y = solve(input_path.read_text(), "X")
    print(f"{format_coordinate(x)},{format_coordinate(y)}")


if __name__ == "__main__":
    main()
