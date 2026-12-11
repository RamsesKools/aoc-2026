from collections import Counter
from math import prod
from pathlib import Path


def parse_input(text: str) -> list[int]:
    return [int(line.strip()) for line in text.splitlines() if line.strip()]


def solve_part1(ids: list[int]) -> int:
    counts = Counter(ids)
    top_three = [item for item, _ in counts.most_common(3)]
    return prod(top_three)


def solve_part2(ids: list[int]) -> int:
    counts = Counter(ids)
    bottom_three = [item for item, _ in counts.most_common()[-3:]]
    return prod(bottom_three)


def test_examples() -> None:
    example_text = """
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
    example_ids = parse_input(example_text)
    assert solve_part1(example_ids) == 186276, f"Expected 186276, got {solve_part1(example_ids)}"
    assert solve_part2(example_ids) == 193050, f"Expected 193050, got {solve_part2(example_ids)}"


def main() -> None:
    test_examples()
    input_path = Path("inputs/day01/puzzle_input.txt")
    text = input_path.read_text(encoding="utf-8")
    ids = parse_input(text)
    print("Part 1:", solve_part1(ids))
    print("Part 2:", solve_part2(ids))


if __name__ == "__main__":
    main()
