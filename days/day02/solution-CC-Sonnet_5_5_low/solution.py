from collections import Counter
from pathlib import Path

COLORS = "roygbv"


def part1(program: str) -> int:
    position = total = 0
    for color in program:
        target = COLORS.index(color)
        total += (target - position - 1) % 6 + 1
        position = target
    return total


def distance(position: int, target: int) -> int:
    return (target - position - 1) % 6 + 1


def part2(program: str) -> int:
    remaining = Counter(COLORS.index(color) for color in program)
    position = total = 0
    while remaining:
        target = max(remaining, key=lambda t: distance(position, t))
        total += distance(position, target)
        position = target
        remaining[target] -= 1
        if not remaining[target]:
            del remaining[target]
    return total


if __name__ == "__main__":
    for program, expected in [("obbvb", 16), ("roygbv", 11), ("vbgyor", 30), ("vvvvvv", 35)]:
        assert part1(program) == expected, program
    for program, expected in [
        ("rybryb", 32),
        ("vrvbvg", 33),
        ("groovyyoyo", 55),
        ("roygbvroygbvroygbv", 103),
    ]:
        assert part2(program) == expected, program
    root = Path(__file__).resolve().parents[3]
    text = (root / "inputs/day02/puzzle_input.txt").read_text().strip()
    print("Part 1:", part1(text))
    print("Part 2:", part2(text))
