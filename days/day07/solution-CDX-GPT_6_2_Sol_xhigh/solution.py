from collections import defaultdict
from collections.abc import Iterator
from fractions import Fraction
from pathlib import Path


INPUT = Path(__file__).resolve().parents[3] / "inputs/day07/puzzle_input.txt"
Point = tuple[Fraction, Fraction]
Equation = tuple[dict[str, Fraction], Point]


def parse_point(text: str) -> Point:
    x, y = text.split(",")
    return Fraction(x), Fraction(y)


def equations(text: str) -> Iterator[Equation]:
    for line in text.splitlines():
        if not line:
            continue
        match line.split():
            case [name, "is", "at", point]:
                terms = ((name, 1),)
                rhs = parse_point(point)
            case [name, "is", offset, "from", origin]:
                terms = ((name, 1), (origin, -1))
                rhs = parse_point(offset)
            case [name, "is", "between", left, "and", right]:
                terms = ((name, 2), (left, -1), (right, -1))
                rhs = (Fraction(0), Fraction(0))
            case _:
                raise ValueError(f"Unknown instruction: {line}")

        coefficients: dict[str, int] = defaultdict(int)
        for variable, factor in terms:
            coefficients[variable] += factor
        yield {variable: Fraction(factor) for variable, factor in coefficients.items() if factor}, rhs


def coordinates(text: str, target: str) -> str:
    # Putting the target last lets us isolate it even when some locations are free.
    def column(name: str) -> tuple[bool, str]:
        return name == target, name

    pivots: dict[str, Equation] = {}
    for coefficients, (x, y) in equations(text):
        while coefficients:
            pivot = min(coefficients, key=column)
            factor = coefficients.pop(pivot)
            if pivot not in pivots:
                pivots[pivot] = (
                    {name: value / factor for name, value in coefficients.items()},
                    (x / factor, y / factor),
                )
                break

            other, (px, py) = pivots[pivot]
            for name, value in other.items():
                new = coefficients.get(name, 0) - factor * value
                if new:
                    coefficients[name] = new
                else:
                    coefficients.pop(name, None)
            x -= factor * px
            y -= factor * py
        else:
            if x or y:
                raise ValueError("Inconsistent location instructions")

    if target not in pivots:
        raise ValueError(f"Cannot determine the coordinates of {target}")
    _, (x, y) = pivots[target]
    return f"{x},{y}"


def part_one(text: str) -> str:
    return coordinates(text, "SHOVEL")


def part_two(text: str) -> str:
    return coordinates(text, "X")


if __name__ == "__main__":
    text = INPUT.read_text()
    print(part_one(text))
    print(part_two(text))
