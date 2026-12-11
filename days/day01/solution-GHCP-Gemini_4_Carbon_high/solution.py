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


def solve_part1(text: str) -> int:
    counts = Counter(parse_ids(text))
    most_common = counts.most_common(4)
    if len(most_common) >= 4 and most_common[2][1] == most_common[3][1]:
        raise ValueError(f"Tie for 3rd most common ID: {most_common}")
    return prod(item_id for item_id, _ in most_common[:3])


def solve_part2(text: str) -> int:
    counts = Counter(parse_ids(text))
    least_common = sorted(counts.items(), key=lambda item: item[1])
    if len(least_common) >= 4 and least_common[2][1] == least_common[3][1]:
        raise ValueError(f"Tie for 3rd least common ID: {least_common[:4]}")
    return prod(item_id for item_id, _ in least_common[:3])


def test_examples() -> None:
    assert solve_part1(EXAMPLE_INPUT) == 186276
    assert solve_part2(EXAMPLE_INPUT) == 193050


def main() -> None:
    test_examples()

    repo_root = Path(__file__).resolve().parents[3]
    input_path = repo_root / "inputs" / "day01" / "puzzle_input.txt"
    puzzle_text = input_path.read_text(encoding="utf-8")

    print(f"Part 1: {solve_part1(puzzle_text)}")
    print(f"Part 2: {solve_part2(puzzle_text)}")


if __name__ == "__main__":
    main()
