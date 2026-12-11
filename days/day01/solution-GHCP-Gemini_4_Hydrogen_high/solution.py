from collections import Counter
from math import prod
from pathlib import Path

INPUT_PATH = Path(__file__).resolve().parents[3] / "inputs" / "day01" / "puzzle_input.txt"

EXAMPLE_INPUT = """\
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


def parse_ids(text: str) -> list[int]:
    return [int(line.strip()) for line in text.splitlines() if line.strip()]


def solve_part1(text: str) -> int:
    counts = Counter(parse_ids(text))
    most_common = counts.most_common(3)
    if len(most_common) < 3:
        raise ValueError("Expected at least 3 distinct IDs")
    if len(counts) > 3:
        fourth_count = counts.most_common(4)[3][1]
        if most_common[2][1] == fourth_count:
            raise ValueError("Tie for 3rd most common ID")
    return prod(item for item, _ in most_common)


def solve_part2(text: str) -> int:
    counts = Counter(parse_ids(text))
    least_common = sorted(counts.items(), key=lambda pair: pair[1])
    if len(least_common) < 3:
        raise ValueError("Expected at least 3 distinct IDs")
    if len(least_common) > 3 and least_common[2][1] == least_common[3][1]:
        raise ValueError("Tie for 3rd least common ID")
    return prod(item for item, _ in least_common[:3])


def test_examples() -> None:
    assert solve_part1(EXAMPLE_INPUT) == 186276
    assert solve_part2(EXAMPLE_INPUT) == 193050


def main() -> None:
    test_examples()
    puzzle_text = INPUT_PATH.read_text(encoding="utf-8")
    print(f"Part 1: {solve_part1(puzzle_text)}")
    print(f"Part 2: {solve_part2(puzzle_text)}")


if __name__ == "__main__":
    main()
