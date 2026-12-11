from collections import Counter
from math import prod
from pathlib import Path


def solve(text: str) -> tuple[int, int]:
    counts = Counter(map(int, text.split()))
    ranked = counts.most_common()
    return (prod(number for number, _ in ranked[:3]),
            prod(number for number, _ in ranked[-3:]))


def main() -> None:
    input_path = Path(__file__).resolve().parents[3] / "inputs/day01/puzzle_input.txt"
    part1, part2 = solve(input_path.read_text())
    print(f"Part 1: {part1}")
    print(f"Part 2: {part2}")


if __name__ == "__main__":
    main()
