"""Advent of Code 2026, Day 1: Dusty Shed."""

from collections import Counter
from math import prod
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
INPUT = ROOT / "inputs" / "day01" / "puzzle_input.txt"

EXAMPLE = """\
57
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


def top_ids(ids: list[int], n: int = 3) -> list[int]:
    counts = Counter(ids).most_common()
    if len(counts) > n and counts[n - 1][1] == counts[n][1]:
        raise ValueError(f"Tie at position {n}: {counts[: n + 1]}")
    return [value for value, _ in counts[:n]]


def bottom_ids(ids: list[int], n: int = 3) -> list[int]:
    counts = sorted(Counter(ids).items(), key=lambda item: item[1])
    if len(counts) > n and counts[n - 1][1] == counts[n][1]:
        raise ValueError(f"Tie at position {n}: {counts[: n + 1]}")
    return [value for value, _ in counts[:n]]


def part1(text: str) -> int:
    return prod(top_ids(parse(text)))


def part2(text: str) -> int:
    return prod(bottom_ids(parse(text)))


def tests() -> None:
    assert sorted(top_ids(parse(EXAMPLE))) == [43, 57, 76]
    assert part1(EXAMPLE) == 186276
    assert sorted(bottom_ids(parse(EXAMPLE))) == [45, 55, 78]
    assert part2(EXAMPLE) == 193050


def main() -> None:
    tests()
    text = INPUT.read_text()
    ids = parse(text)
    counts = Counter(ids).most_common()
    print(f"{len(ids)} IDs, {len(set(ids))} distinct")
    print(f"most common: {counts[:5]}, least common: {counts[::-1][:5]}")
    print("Part 1:", part1(text))
    print("Part 2:", part2(text))


if __name__ == "__main__":
    main()
