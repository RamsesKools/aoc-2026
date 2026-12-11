from collections import Counter
import math
from pathlib import Path


def solve_part1(text: str) -> int:
    ids = [int(line) for line in text.strip().splitlines() if line.strip()]
    top3 = [item for item, _ in Counter(ids).most_common(3)]
    return math.prod(top3)


def solve_part2(text: str) -> int:
    ids = [int(line) for line in text.strip().splitlines() if line.strip()]
    bottom3 = [item for item, _ in Counter(ids).most_common()[-3:]]
    return math.prod(bottom3)


def main() -> None:
    example = """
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
    assert solve_part1(example) == 186276, f"Expected 186276, got {solve_part1(example)}"
    assert solve_part2(example) == 193050, f"Expected 193050, got {solve_part2(example)}"

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day01" / "puzzle_input.txt"
    puzzle_input = input_path.read_text(encoding="utf-8")
    print("Part 1:", solve_part1(puzzle_input))
    print("Part 2:", solve_part2(puzzle_input))


if __name__ == "__main__":
    main()
