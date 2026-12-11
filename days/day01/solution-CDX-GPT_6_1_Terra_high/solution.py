from collections import Counter
from math import prod
from pathlib import Path
import sys


def solve(text: str) -> tuple[int, int]:
    counts = Counter(map(int, text.split()))
    ranked = counts.most_common()
    if len(ranked) < 3:
        raise ValueError("Expected at least three distinct IDs")
    if len(ranked) > 3 and ranked[2][1] == ranked[3][1]:
        raise ValueError("The third most common ID is tied")
    if len(ranked) > 3 and ranked[-3][1] == ranked[-4][1]:
        raise ValueError("The third least common ID is tied")
    return (
        prod(identifier for identifier, _ in ranked[:3]),
        prod(identifier for identifier, _ in ranked[-3:]),
    )


def main() -> None:
    default_input = Path(__file__).resolve().parents[3] / "inputs/day01/puzzle_input.txt"
    input_path = sys.argv[1] if len(sys.argv) > 1 else str(default_input)
    text = sys.stdin.read() if input_path == "-" else Path(input_path).read_text()
    part1, part2 = solve(text)
    print(f"Part 1: {part1}")
    print(f"Part 2: {part2}")


if __name__ == "__main__":
    main()
