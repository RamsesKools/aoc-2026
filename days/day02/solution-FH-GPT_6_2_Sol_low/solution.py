from collections import Counter
from pathlib import Path


CYCLE = "roygbv"
COLORS = {color: index for index, color in enumerate(CYCLE)}


def part1(program: str) -> int:
    distance = 0
    current = COLORS["r"]
    for color in program:
        target = COLORS[color]
        distance += (target - current) % len(COLORS) or len(COLORS)
        current = target
    return distance


def part2(program: str) -> int:
    counts = Counter(program)
    # Greedy order from red: stay on the current color first,
    # then try the preceding colors around the cycle.
    order = CYCLE[0] + CYCLE[:0:-1]
    return part1("".join(color * counts[color] for color in order))


if __name__ == "__main__":
    for example, expected in [("obbvb", 16), ("roygbv", 11), ("vbgyor", 30), ("vvvvvv", 35)]:
        assert part1(example) == expected

    for example, expected in [
        ("rybryb", 32),
        ("vrvbvg", 33),
        ("groovyyoyo", 55),
        ("roygbvroygbvroygbv", 103),
    ]:
        assert part2(example) == expected

    root = Path(__file__).resolve().parents[3]
    program = (root / "inputs/day02/puzzle_input.txt").read_text().strip()
    print(f"Part One: {part1(program)}")
    print(f"Part Two: {part2(program)}")
