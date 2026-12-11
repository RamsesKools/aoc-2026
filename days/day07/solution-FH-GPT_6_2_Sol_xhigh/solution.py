from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from pathlib import Path


type Point = tuple[Fraction, Fraction]
type Equation = tuple[dict[str, int], Point]
type Pivot = tuple[dict[str, Fraction], Point]

DEFAULT_INPUT = Path(__file__).resolve().parents[3] / "inputs/day07/puzzle_input.txt"
ORIGIN = Fraction(0), Fraction(0)


def parse_point(text: str) -> Point:
    x, y = text.split(",")
    return Fraction(x), Fraction(y)


def parse_instructions(text: str) -> list[Equation]:
    equations: list[Equation] = []
    for line in text.splitlines():
        match line.split():
            case []:
                continue
            case [name, "is", "at", coordinates]:
                equations.append(({name: 1}, parse_point(coordinates)))
            case [name, "is", offset, "from", origin]:
                coeffs = Counter({name: 1})
                coeffs.subtract((origin,))
                equations.append((coeffs, parse_point(offset)))
            case [name, "is", "between", first, "and", second]:
                coeffs = Counter({name: 2})
                coeffs.subtract((first, second))
                equations.append((coeffs, ORIGIN))
            case _:
                raise ValueError(f"Invalid instruction: {line!r}")
    return equations


def locate(equations: list[Equation], target: str) -> Point:
    """Use sparse Gaussian elimination, sharing the work for both coordinates."""
    pivots: dict[str, Pivot] = {}
    for coefficients, (x, y) in sorted(equations, key=lambda equation: len(equation[0])):
        row = {name: Fraction(c) for name, c in coefficients.items() if c}
        while row:
            # Order the target last, so its pivot row can only contain the target.
            name = min(row, key=lambda name: (name == target, name))
            scale = row[name]
            if name not in pivots:
                pivots[name] = ({n: c / scale for n, c in row.items()}, (x / scale, y / scale))
                break

            pivot, (px, py) = pivots[name]
            for n, coeff in pivot.items():
                updated = row.get(n, 0) - scale * coeff
                if updated:
                    row[n] = updated
                else:
                    row.pop(n, None)
            x -= scale * px
            y -= scale * py
        else:
            if x or y:
                raise ValueError("Inconsistent location instructions")

    if target not in pivots:
        raise ValueError(f"Location {target} cannot be uniquely determined")
    return pivots[target][1]


def main() -> None:
    parser = ArgumentParser()
    parser.add_argument("input", type=Path, nargs="?", default=DEFAULT_INPUT)
    parser.add_argument("--part", type=int, choices=(1, 2), help="solve only the selected part")
    args = parser.parse_args()
    equations = parse_instructions(args.input.read_text())
    for part, target in enumerate(("SHOVEL", "X"), start=1):
        if args.part is None or args.part == part:
            x, y = locate(equations, target)
            print(f"{x},{y}")


if __name__ == "__main__":
    main()
