from collections import Counter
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


def solve(text: str) -> int:
    ids = [int(line) for line in text.split()]
    counts = Counter(ids)
    if len(counts) < 3:
        raise ValueError("The list must contain at least three distinct IDs")
    top_three = [identifier for identifier, _ in counts.most_common(3)]
    product = 1
    for identifier in top_three:
        product *= identifier
    return product


def solve_part2(text: str) -> int:
    ids = [int(line) for line in text.split()]
    counts = Counter(ids)
    if len(counts) < 3:
        raise ValueError("The list must contain at least three distinct IDs")
    least_three = sorted(counts.items(), key=lambda item: item[1])[:3]
    product = 1
    for identifier, _ in least_three:
        product *= identifier
    return product


if __name__ == "__main__":
    assert solve(EXAMPLE) == 186276
    assert solve_part2(EXAMPLE) == 193050
    input_path = Path(__file__).resolve().parents[3] / "inputs/day01/puzzle_input.txt"
    puzzle_input = input_path.read_text()
    print(f"Part One: {solve(puzzle_input)}")
    print(f"Part Two: {solve_part2(puzzle_input)}")
