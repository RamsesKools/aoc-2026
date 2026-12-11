from collections import Counter
from math import prod
from pathlib import Path


def part1(ids):
    return prod(item for item, _ in Counter(ids).most_common(3))


def part2(ids):
    return prod(item for item, _ in Counter(ids).most_common()[-3:])


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[3]
    ids = list(map(int, (root / "inputs/day01/puzzle_input.txt").read_text().split()))
    print(part1(ids))
    print(part2(ids))
