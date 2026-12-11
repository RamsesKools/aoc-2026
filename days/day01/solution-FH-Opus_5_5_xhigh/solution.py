"""Advent of Code 2026 day 1: Dusty Shed."""

from collections import Counter
from math import prod
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
INPUT = ROOT / "inputs" / "day01" / "puzzle_input.txt"

EXAMPLE = """57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76
"""


def parse(text: str) -> list[int]:
    return [int(line) for line in text.split()]


def part1(ids: list[int]) -> int:
    counts = Counter(ids).most_common()
    top = counts[:3]
    if len(counts) > 3 and counts[3][1] == top[-1][1]:
        raise ValueError(f"tie for third place: {counts[:5]}")
    return prod(value for value, _ in top)


def part2(ids: list[int]) -> int:
    counts = sorted(Counter(ids).items(), key=lambda item: item[1])
    bottom = counts[:3]
    if len(counts) > 3 and counts[3][1] == bottom[-1][1]:
        raise ValueError(f"tie for third-least place: {counts[:5]}")
    return prod(value for value, _ in bottom)


def main() -> None:
    assert part1(parse(EXAMPLE)) == 186276
    assert part2(parse(EXAMPLE)) == 193050
    ids = parse(INPUT.read_text())
    print("Part 1:", part1(ids))
    print("Part 2:", part2(ids))


if __name__ == "__main__":
    main()
