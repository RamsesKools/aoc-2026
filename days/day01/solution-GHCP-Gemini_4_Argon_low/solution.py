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


def parse(text: str) -> list[int]:
    return [int(line) for line in text.splitlines() if line.strip()]


def solve_part1(ids: list[int]) -> int:
    counts = Counter(ids)
    most_common = counts.most_common(3)
    return prod(item_id for item_id, _ in most_common)


def solve_part2(ids: list[int]) -> int:
    counts = Counter(ids)
    least_common = counts.most_common()[-3:]
    return prod(item_id for item_id, _ in least_common)


def main() -> None:
    example_ids = parse(EXAMPLE_INPUT)
    assert solve_part1(example_ids) == 186276, "Example Part 1 failed"
    assert solve_part2(example_ids) == 193050, "Example Part 2 failed"

    input_path = Path("inputs/day01/puzzle_input.txt")
    ids = parse(input_path.read_text())
    counts = Counter(ids)
    print("Top 5 counts:", counts.most_common(5))
    print("Bottom 5 counts:", counts.most_common()[-5:])
    print("Part 1:", solve_part1(ids))
    print("Part 2:", solve_part2(ids))


if __name__ == "__main__":
    main()
