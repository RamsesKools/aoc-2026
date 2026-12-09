"""Advent of Code 2026 Day 1 - Dusty Shed."""

from collections import Counter
from pathlib import Path

INPUT = Path(__file__).resolve().parents[3] / "inputs" / "day01" / "puzzle_input.txt"


def load_counts(text: str) -> Counter:
    return Counter(int(line) for line in text.split() if line.strip())


def top_three(counts: Counter) -> list[tuple[int, int]]:
    return counts.most_common(3)


def bottom_three(counts: Counter) -> list[tuple[int, int]]:
    return sorted(counts.items(), key=lambda kv: kv[1])[:3]


def solve(text: str) -> int:
    counts = load_counts(text)
    product = 1
    for id_, _ in top_three(counts):
        product *= id_
    return product


def solve_part_two(text: str) -> int:
    counts = load_counts(text)
    product = 1
    for id_, _ in bottom_three(counts):
        product *= id_
    return product


def main() -> None:
    example = """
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
    assert solve(example) == 186276, "example check failed"

    assert solve_part_two(example) == 193050, "part two example check failed"

    text = INPUT.read_text()
    counts = load_counts(text)
    ordered = counts.most_common()
    print("Top 5:", ordered[:5])
    print("Bottom 5:", ordered[-5:])
    # Check for ties around the third least-common place.
    third_least = ordered[-3][1]
    tied = [id_ for id_, c in ordered if c == third_least]
    print("Count at third-least place:", third_least, "IDs with that count:", tied)
    print("Part one answer:", solve(text))
    print("Part two answer:", solve_part_two(text))


if __name__ == "__main__":
    main()