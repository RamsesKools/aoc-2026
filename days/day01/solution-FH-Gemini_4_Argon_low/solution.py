from collections import Counter
from math import prod
from pathlib import Path


def parse_input(text: str) -> list[int]:
    return [int(line) for line in text.strip().splitlines() if line.strip()]


def solve_part1(ids: list[int]) -> int:
    counts = Counter(ids)
    most_common_three = [item for item, _ in counts.most_common(3)]
    return prod(most_common_three)


def solve_part2(ids: list[int]) -> int:
    counts = Counter(ids)
    least_common_three = [item for item, _ in counts.most_common()[-3:]]
    return prod(least_common_three)


def test_example() -> None:
    example = """57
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
76"""
    parsed = parse_input(example)
    assert solve_part1(parsed) == 186276
    assert solve_part2(parsed) == 193050


if __name__ == "__main__":
    test_example()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day01" / "puzzle_input.txt"
    ids = parse_input(input_path.read_text())
    counts = Counter(ids)
    print("Bottom 5:", counts.most_common()[-5:])
    print("Part 1:", solve_part1(ids))
    print("Part 2:", solve_part2(ids))
