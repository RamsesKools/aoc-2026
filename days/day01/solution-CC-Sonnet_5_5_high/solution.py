"""Day 1: Dusty Shed, see part1.md and part2.md."""

from collections import Counter
from math import prod
from pathlib import Path

INPUT = Path(__file__).resolve().parents[3] / "inputs" / "day01" / "puzzle_input.txt"


def part_one(ids: list[int]) -> int:
    return prod(item for item, _ in Counter(ids).most_common(3))


def part_two(ids: list[int]) -> int:
    return prod(item for item, _ in Counter(ids).most_common()[-3:])


def main() -> None:
    ids = [int(line) for line in INPUT.read_text().splitlines()]
    print(f"Part one: {part_one(ids)}")
    print(f"Part two: {part_two(ids)}")


if __name__ == "__main__":
    main()
