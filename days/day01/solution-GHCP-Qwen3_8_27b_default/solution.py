"""Day 1: Dusty Shed.

Part One: multiply the three most common IDs together.
Part Two: multiply the three least common IDs together.
"""
import math
from collections import Counter
from pathlib import Path


def _counts(input_text: str) -> Counter:
    return Counter(int(tok) for tok in input_text.split())


def solve_part1(input_text: str) -> int:
    counts = _counts(input_text)
    top_three = [id for id, _ in counts.most_common(3)]
    return math.prod(top_three)


def solve_part2(input_text: str) -> int:
    counts = _counts(input_text)
    least_three = [id for id, _ in sorted(counts.items(), key=lambda kv: (kv[1], kv[0]))[:3]]
    return math.prod(least_three)


def main() -> None:
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day01" / "puzzle_input.txt"
    text = input_path.read_text()
    print("Part 1:", solve_part1(text))
    print("Part 2:", solve_part2(text))


if __name__ == "__main__":
    main()
