from collections import Counter
from pathlib import Path

COLORS = "roygbv"


def distance(position: int, target: int) -> int:
    result = (target - position) % 6
    return 6 if result == 0 else result


def rearranged_distance(program: str) -> int:
    counts = Counter(program.strip())
    position = 0
    total = 0

    while counts:
        instruction = max(
            counts,
            key=lambda color: distance(position, COLORS.index(color)),
        )
        counts[instruction] -= 1
        if counts[instruction] == 0:
            del counts[instruction]

        target = COLORS.index(instruction)
        total += distance(position, target)
        position = target

    return total


if __name__ == "__main__":
    examples = {
        "rybryb": 32,
        "vrvbvg": 33,
        "groovyyoyo": 55,
        "roygbvroygbvroygbv": 103,
    }
    for program, expected in examples.items():
        actual = rearranged_distance(program)
        assert actual == expected, (program, expected, actual)

    puzzle_input = Path("inputs/day02/puzzle_input.txt").read_text().strip()
    print(rearranged_distance(puzzle_input))
