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


def parse_input(text: str) -> list[int]:
    return [int(line.strip()) for line in text.splitlines() if line.strip()]


def part1(ids: list[int]) -> int:
    counts = Counter(ids)
    top_three = counts.most_common(3)
    return prod(item_id for item_id, _ in top_three)


def part2(ids: list[int]) -> int:
    counts = Counter(ids)
    bottom_three = counts.most_common()[-3:]
    return prod(item_id for item_id, _ in bottom_three)


def test_examples() -> None:
    example_ids = parse_input(EXAMPLE_INPUT)
    assert part1(example_ids) == 186276
    assert part2(example_ids) == 193050


def main() -> None:
    test_examples()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day01" / "puzzle_input.txt"
    ids = parse_input(input_path.read_text(encoding="utf-8"))
    print(f"Part 1: {part1(ids)}")
    print(f"Part 2: {part2(ids)}")


if __name__ == "__main__":
    main()
