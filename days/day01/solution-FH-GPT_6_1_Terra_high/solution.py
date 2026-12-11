from collections import Counter
from math import prod
from pathlib import Path
import sys


DEFAULT_INPUT = Path(__file__).resolve().parents[3] / "inputs/day01/puzzle_input.txt"


def frequency_product(text: str, *, most: bool) -> int:
    counts = Counter(map(int, text.split()))
    ordered = sorted(counts.items(), key=lambda item: item[1], reverse=most)
    if len(ordered) < 3:
        raise ValueError("Expected at least three distinct IDs")
    if len(ordered) > 3 and ordered[2][1] == ordered[3][1]:
        raise ValueError("The third ID is tied with another ID")
    return prod(identifier for identifier, _ in ordered[:3])


def solve(text: str) -> tuple[int, int]:
    return frequency_product(text, most=True), frequency_product(text, most=False)


def main() -> None:
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_INPUT
    part1, part2 = solve(input_path.read_text())
    print(f"Part 1: {part1}")
    print(f"Part 2: {part2}")


if __name__ == "__main__":
    main()
