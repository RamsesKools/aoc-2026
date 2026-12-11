from collections import Counter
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


def parse_input(text: str) -> list[int]:
    return [int(line) for line in text.splitlines() if line.strip()]


def solve_part1(ids: list[int]) -> int:
    counts = Counter(ids)
    most_common = counts.most_common(4)
    if len(most_common) >= 4 and most_common[2][1] == most_common[3][1]:
        raise ValueError(f"Tie for 3rd most common ID: {most_common}")
    result = 1
    for item_id, _ in most_common[:3]:
        result *= item_id
    return result


def solve_part2(ids: list[int]) -> int:
    counts = Counter(ids)
    least_common = sorted(counts.items(), key=lambda item: item[1])
    if len(least_common) >= 4 and least_common[2][1] == least_common[3][1]:
        raise ValueError(f"Tie for 3rd least common ID: {least_common[:5]}")
    result = 1
    for item_id, _ in least_common[:3]:
        result *= item_id
    return result


def test_example() -> None:
    example_ids = parse_input(EXAMPLE_INPUT)
    assert solve_part1(example_ids) == 186276
    assert solve_part2(example_ids) == 193050


def main() -> None:
    test_example()
    root = Path(__file__).resolve().parents[3]
    puzzle_input = (root / "inputs" / "day01" / "puzzle_input.txt").read_text()
    ids = parse_input(puzzle_input)
    print(f"Part 1: {solve_part1(ids)}")
    print(f"Part 2: {solve_part2(ids)}")


if __name__ == "__main__":
    main()
