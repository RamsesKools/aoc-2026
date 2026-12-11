from collections import Counter
from math import prod
from pathlib import Path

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
    return [int(line) for line in text.splitlines() if line.strip()]


def solve_part1(ids: list[int]) -> int:
    counts = Counter(ids)
    most_common = counts.most_common(4)
    if len(most_common) > 3 and most_common[2][1] == most_common[3][1]:
        raise ValueError(f"Tie for 3rd most common ID: {most_common}")
    return prod(item_id for item_id, _ in most_common[:3])


def solve_part2(ids: list[int]) -> int:
    counts = Counter(ids)
    least_common = sorted(counts.items(), key=lambda item: item[1])
    if len(least_common) > 3 and least_common[2][1] == least_common[3][1]:
        raise ValueError(f"Tie for 3rd least common ID: {least_common[:4]}")
    return prod(item_id for item_id, _ in least_common[:3])


def main() -> None:
    example_ids = parse_ids(EXAMPLE_INPUT)
    example_part1 = solve_part1(example_ids)
    assert example_part1 == 186276, f"Expected 186276, got {example_part1}"
    example_part2 = solve_part2(example_ids)
    assert example_part2 == 193050, f"Expected 193050, got {example_part2}"

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day01" / "puzzle_input.txt"
    puzzle_ids = parse_ids(input_path.read_text(encoding="utf-8"))
    part1_answer = solve_part1(puzzle_ids)
    part2_answer = solve_part2(puzzle_ids)
    print(f"Part 1: {part1_answer}")
    print(f"Part 2: {part2_answer}")


if __name__ == "__main__":
    main()
