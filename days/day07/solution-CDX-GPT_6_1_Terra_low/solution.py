from fractions import Fraction
from pathlib import Path
import re


def parse(text):
    instructions = {}
    for line in text.splitlines():
        name, description = line.split(" is ", 1)
        if match := re.fullmatch(r"at (-?\d+),(-?\d+)", description):
            instructions[name] = ("at", int(match[1]), int(match[2]))
        elif match := re.fullmatch(r"([+-]?\d+),([+-]?\d+) from ([A-Z]+)", description):
            instructions[name] = ("from", int(match[1]), int(match[2]), match[3])
        elif match := re.fullmatch(r"between ([A-Z]+) and ([A-Z]+)", description):
            instructions[name] = ("between", match[1], match[2])
        else:
            raise ValueError(f"Invalid instruction: {line}")

    return instructions


def shovel_coordinates(text):
    instructions = parse(text)
    coordinates = {}
    visiting = set()
    stack = [("SHOVEL", False)]
    while stack:
        name, expanded = stack.pop()
        if name in coordinates:
            continue
        instruction = instructions[name]
        kind = instruction[0]
        if expanded:
            visiting.remove(name)
            if kind == "from":
                _, dx, dy, source = instruction
                x, y = coordinates[source]
                coordinates[name] = (x + dx, y + dy)
            else:
                _, left, right = instruction
                x1, y1 = coordinates[left]
                x2, y2 = coordinates[right]
                coordinates[name] = ((x1 + x2) / 2, (y1 + y2) / 2)
        elif kind == "at":
            coordinates[name] = (Fraction(instruction[1]), Fraction(instruction[2]))
        else:
            if name in visiting:
                raise ValueError(f"Circular dependency at {name}")
            visiting.add(name)
            stack.append((name, True))
            dependencies = [instruction[3]] if kind == "from" else instruction[1:]
            for dependency in dependencies:
                if dependency not in coordinates:
                    stack.append((dependency, False))
    return coordinates["SHOVEL"]


def find_x(text):
    instructions = [
        next(iter(parse(line).items())) for line in text.splitlines()
    ]
    pivots = {}
    for name, rule in instructions:
        coefficients = {name: Fraction(1)}
        result = (Fraction(0), Fraction(0))

        def add(variable, coefficient):
            coefficients[variable] = coefficients.get(variable, 0) + coefficient
            if coefficients[variable] == 0:
                del coefficients[variable]

        if rule[0] == "at":
            result = (Fraction(rule[1]), Fraction(rule[2]))
        elif rule[0] == "from":
            add(rule[3], -1)
            result = (Fraction(rule[1]), Fraction(rule[2]))
        else:
            add(rule[1], Fraction(-1, 2))
            add(rule[2], Fraction(-1, 2))

        while coefficients:
            pivot = min(coefficients, key=lambda v: (v == "X", v))
            factor = coefficients[pivot]
            if pivot not in pivots:
                coefficients = {v: c / factor for v, c in coefficients.items()}
                result = tuple(value / factor for value in result)
                pivots[pivot] = (coefficients, result)
                break
            other, other_result = pivots[pivot]
            for variable, coefficient in other.items():
                add(variable, -factor * coefficient)
            result = tuple(a - factor * b for a, b in zip(result, other_result))
        else:
            if result != (0, 0):
                raise ValueError("Inconsistent location instructions")

    if "X" not in pivots or len(pivots["X"][0]) != 1:
        raise ValueError("X is not uniquely determined")
    return pivots["X"][1]


def main():
    path = Path("inputs/day07/puzzle_input.txt")
    text = path.read_text()
    for coordinates in (shovel_coordinates(text), find_x(text)):
        x, y = coordinates
        print(f"{x},{y}")


if __name__ == "__main__":
    main()
