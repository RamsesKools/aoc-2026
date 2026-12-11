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
    return [int(line) for line in text.strip().splitlines() if line.strip()]


def solve_part1(ids: list[int]) -> int:
    counts = Counter(ids)
    top3 = [item_id for item_id, _ in counts.most_common(3)]
    return prod(top3)


def solve_part2(ids: list[int]) -> int:
    counts = Counter(ids)
    bottom3 = [item_id for item_id, _ in counts.most_common()[-3:]]
    return prod(bottom3)


def main() -> None:
    example_ids = parse_input(EXAMPLE)
    assert solve_part1(example_ids) == 186276
    assert solve_part2(example_ids) == 193050

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day01" / "puzzle_input.txt"
    ids = parse_input(input_path.read_text())
    print(f"Part 1: {solve_part1(ids)}")
    print(f"Part 2: {solve_part2(ids)}")


if __name__ == "__main__":
    main()
