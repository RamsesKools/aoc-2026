from pathlib import Path
from collections import Counter


COLORS = "roygbv"
COLOR_INDEX = {color: index for index, color in enumerate(COLORS)}


def travel_distance(program: str) -> int:
    position = 0
    distance = 0
    for color in program:
        target = COLOR_INDEX[color]
        step = (target - position) % len(COLORS)
        if step == 0:
            step = len(COLORS)
        position = (position + step) % len(COLORS)
        distance += step
    return distance


def rearranged_travel_distance(program: str) -> int:
    remaining = Counter(program)
    position = 0
    distance = 0

    for _ in program:
        best_color = max(
            (color for color in COLORS if remaining[color]),
            key=lambda color: (COLOR_INDEX[color] - position) % len(COLORS)
            or len(COLORS),
        )
        step = (COLOR_INDEX[best_color] - position) % len(COLORS)
        if step == 0:
            step = len(COLORS)
        position = (position + step) % len(COLORS)
        distance += step
        remaining[best_color] -= 1

    return distance


def main() -> None:
    part_one_examples = {
        "obbvb": 16,
        "roygbv": 11,
        "vbgyor": 30,
        "vvvvvv": 35,
    }
    for program, expected in part_one_examples.items():
        actual = travel_distance(program)
        assert actual == expected, (program, actual, expected)

    part_two_examples = {
        "rybryb": 32,
        "vrvbvg": 33,
        "groovyyoyo": 55,
        "roygbvroygbvroygbv": 103,
    }
    for program, expected in part_two_examples.items():
        actual = rearranged_travel_distance(program)
        assert actual == expected, (program, actual, expected)

    repo_root = Path(__file__).resolve().parents[3]
    program = "".join(
        (repo_root / "inputs/day02/puzzle_input.txt").read_text().split()
    )
    invalid = set(program) - set(COLORS)
    if invalid:
        raise ValueError(f"Unexpected waypoint colors: {sorted(invalid)}")
    print(rearranged_travel_distance(program))


if __name__ == "__main__":
    main()
