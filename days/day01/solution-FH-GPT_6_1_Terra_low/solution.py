from collections import Counter
from math import prod
from pathlib import Path


def part1(text: str) -> int:
    counts = Counter(map(int, text.split()))
    return prod(number for number, _ in counts.most_common(3))


def part2(text: str) -> int:
    counts = Counter(map(int, text.split()))
    return prod(number for number, _ in counts.most_common()[-3:])


if __name__ == "__main__":
    input_path = Path(__file__).resolve().parents[3] / "inputs/day01/puzzle_input.txt"
    text = input_path.read_text()
    print("Part 1:", part1(text))
    print("Part 2:", part2(text))
