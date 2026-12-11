from collections import Counter
from math import prod
from pathlib import Path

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


def parse_input(text: str) -> list[int]:
    return [int(line.strip()) for line in text.splitlines() if line.strip()]


def solve_part1(ids: list[int]) -> int:
    counts = Counter(ids)
    most_common = counts.most_common()
    if len(most_common) > 3 and most_common[2][1] == most_common[3][1]:
        raise ValueError(f"Tie for 3rd most common: {most_common[:5]}")
    return prod(item_id for item_id, _ in most_common[:3])


def solve_part2(ids: list[int]) -> int:
    counts = Counter(ids)
    least_common = sorted(counts.items(), key=lambda item: item[1])
    if len(least_common) > 3 and least_common[2][1] == least_common[3][1]:
        raise ValueError(f"Tie for 3rd least common: {least_common[:5]}")
    return prod(item_id for item_id, _ in least_common[:3])


def main() -> None:
    example_ids = parse_input(EXAMPLE)
    assert solve_part1(example_ids) == 186276
    assert solve_part2(example_ids) == 193050

    input_path = Path("inputs/day01/puzzle_input.txt")
    puzzle_ids = parse_input(input_path.read_text())
    print(f"Part 1: {solve_part1(puzzle_ids)}")
    print(f"Part 2: {solve_part2(puzzle_ids)}")


if __name__ == "__main__":
    main()
