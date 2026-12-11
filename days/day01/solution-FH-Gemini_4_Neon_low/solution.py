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


def parse(text: str) -> list[int]:
    return [int(line) for line in text.splitlines() if line.strip()]


def solve_part1(ids: list[int]) -> int:
    counts = Counter(ids)
    top3 = [item for item, _ in counts.most_common(3)]
    return prod(top3)


def solve_part2(ids: list[int]) -> int:
    counts = Counter(ids)
    bottom3 = [item for item, _ in counts.most_common()[-3:]]
    return prod(bottom3)


def main() -> None:
    example_ids = parse(EXAMPLE)
    example_p1 = solve_part1(example_ids)
    assert example_p1 == 186276, f"Expected 186276, got {example_p1}"
    example_p2 = solve_part2(example_ids)
    assert example_p2 == 193050, f"Expected 193050, got {example_p2}"

    input_path = Path("inputs/day01/puzzle_input.txt")
    ids = parse(input_path.read_text())
    counts = Counter(ids)
    print("Bottom 5 counts:", counts.most_common()[-5:])
    print("Part 1:", solve_part1(ids))
    print("Part 2:", solve_part2(ids))


if __name__ == "__main__":
    main()
