from collections import Counter
from math import prod
from pathlib import Path


def part1(ids):
    return prod(item_id for item_id, _ in Counter(ids).most_common(3))


def part2(ids):
    counts = Counter(ids)
    return prod(sorted(counts, key=counts.__getitem__)[:3])


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[3]
    path = root / "inputs/day01/puzzle_input.txt"
    ids = list(map(int, path.read_text().split()))
    print(part1(ids))
    print(part2(ids))
