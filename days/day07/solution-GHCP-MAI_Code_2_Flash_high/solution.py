import re
from fractions import Fraction
from pathlib import Path


AT_RE = re.compile(r"^(.+) is at (-?\d+),(-?\d+)$")
FROM_RE = re.compile(r"^(.+) is ([+-]?\d+),([+-]?\d+) from (.+)$")
BETWEEN_RE = re.compile(r"^(.+) is between (.+) and (.+)$")


def parse_instructions(lines: list[str]):
    names: set[str] = set()
    constraints = []

    for line in lines:
        line = line.strip()
        if not line:
            continue

        match = AT_RE.match(line)
        if match:
            name, x, y = match.groups()
            names.update((name,))
            constraints.append(("at", name, Fraction(int(x)), Fraction(int(y))))
            continue

        match = FROM_RE.match(line)
        if match:
            name, dx, dy, base_name = match.groups()
            names.update((name, base_name))
            constraints.append(("from", name, base_name, Fraction(int(dx)), Fraction(int(dy))))
            continue

        match = BETWEEN_RE.match(line)
        if match:
            name, left_name, right_name = match.groups()
            names.update((name, left_name, right_name))
            constraints.append(("between", name, left_name, right_name))
            continue

        raise ValueError(f"Invalid instruction: {line}")

    return sorted(names), constraints


def solve_coordinate(lines: list[str], target: str, axis: int) -> Fraction:
    names, constraints = parse_instructions(lines)
    if target not in names:
        raise ValueError(f"Unknown location: {target}")

    index = {name: i for i, name in enumerate(names)}
    rows = []

    for constraint in constraints:
        kind = constraint[0]
        if kind == "at":
            _, name, x, y = constraint
            rows.append(({index[name]: Fraction(1)}, x if axis == 0 else y))
        elif kind == "from":
            _, name, base_name, dx, dy = constraint
            rhs = dx if axis == 0 else dy
            rows.append(({index[name]: Fraction(1), index[base_name]: Fraction(-1)}, rhs))
        else:
            _, name, left_name, right_name = constraint
            rows.append(({
                index[name]: Fraction(2),
                index[left_name]: Fraction(-1),
                index[right_name]: Fraction(-1),
            }, Fraction(0)))

    pivot_row = 0
    pivots = []
    for column in range(len(names)):
        pivot = next(
            (row for row in range(pivot_row, len(rows)) if rows[row][0].get(column, 0) != 0),
            None,
        )
        if pivot is None:
            continue

        rows[pivot_row], rows[pivot] = rows[pivot], rows[pivot_row]
        coefficients, rhs = rows[pivot_row]
        pivot_value = coefficients[column]
        coefficients = {c: value / pivot_value for c, value in coefficients.items()}
        rhs /= pivot_value

        for row in range(len(rows)):
            if row == pivot_row:
                continue
            coefficients_row, rhs_row = rows[row]
            factor = coefficients_row.get(column, 0)
            if factor:
                keys = set(coefficients_row) | set(coefficients)
                coefficients_row = {
                    c: coefficients_row.get(c, 0) - factor * coefficients.get(c, 0)
                    for c in keys
                }
                coefficients_row = {c: value for c, value in coefficients_row.items() if value}
                rhs_row -= factor * rhs
                rows[row] = (coefficients_row, rhs_row)

        rows[pivot_row] = (coefficients, rhs)
        pivots.append(column)
        pivot_row += 1

    for coefficients, rhs in rows:
        if not coefficients and rhs != 0:
            raise ValueError("Coordinate constraints are inconsistent")

    target_index = index[target]
    for row in range(pivot_row):
        coefficients, rhs = rows[row]
        if target_index in coefficients:
            other_free = {
                column: value
                for column, value in coefficients.items()
                if column != target_index and column not in pivots
            }
            if any(column not in pivots for column in coefficients if column != target_index):
                raise ValueError(f"Coordinate for {target} is not uniquely determined")
            pivot_columns = {
                column for column in coefficients
                if column != target_index
            }
            if pivot_columns:
                raise ValueError(f"Coordinate for {target} is coupled to another pivot")
            return rhs

    raise ValueError(f"Coordinate for {target} is not uniquely determined")


def shovel_coordinates(lines: list[str]) -> tuple[int, int]:
    x = solve_coordinate(lines, "SHOVEL", 0)
    y = solve_coordinate(lines, "SHOVEL", 1)
    if x.denominator != 1 or y.denominator != 1:
        raise ValueError("SHOVEL has a non-integral coordinate")
    return int(x), int(y)


def location_x(lines: list[str]) -> tuple[int, int]:
    x = solve_coordinate(lines, "X", 0)
    y = solve_coordinate(lines, "X", 1)
    if x.denominator != 1 or y.denominator != 1:
        raise ValueError("X has a non-integral coordinate")
    return int(x), int(y)


def main() -> None:
    example = """\
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
""".splitlines()
    assert shovel_coordinates(example) == (10185, 13797)

    input_path = Path(__file__).parents[3] / "inputs" / "day07" / "puzzle_input.txt"
    lines = input_path.read_text().splitlines()
    shovel_x, shovel_y = shovel_coordinates(lines)
    x, y = location_x(lines)
    assert (shovel_x, shovel_y) == (15684, 14878)
    print(f"SHOVEL={shovel_x},{shovel_y}")
    print(f"X={x},{y}")


if __name__ == "__main__":
    main()
