from collections import Counter
from math import prod
from pathlib import Path

INPUT = Path(__file__).parents[3] / "inputs/day01/puzzle_input.txt"
EXAMPLE = "57 57 55 57 76 78 57 45 43 78 43 76 43 78 57 45 57 76 43 43 76"


def part1(ids: list[int]) -> int:
    return prod(i for i, _ in Counter(ids).most_common(3))


def part2(ids: list[int]) -> int:
    return prod(i for i, _ in Counter(ids).most_common()[-3:])


if __name__ == "__main__":
    assert part1([int(x) for x in EXAMPLE.split()]) == 186276
    assert part2([int(x) for x in EXAMPLE.split()]) == 193050
    ids = [int(x) for x in INPUT.read_text().split()]
    print("top counts:", Counter(ids).most_common(6))
    print("part1:", part1(ids))
    print("bottom counts:", Counter(ids).most_common()[-8:])
    print("part2:", part2(ids))
