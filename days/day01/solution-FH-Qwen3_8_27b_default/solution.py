import os
from collections import Counter


def _parse(input_text: str) -> Counter:
    nums = [int(line) for line in input_text.split() if line.strip()]
    return Counter(nums)


def solve_least_common(input_text: str) -> int:
    """Part Two: multiply the three least common IDs."""
    counts = _parse(input_text)
    least = sorted(counts.items(), key=lambda kv: (kv[1], kv[0]))
    return least[0][0] * least[1][0] * least[2][0]


def solve_most_common(input_text: str) -> int:
    """Part One: multiply the three most common IDs."""
    counts = _parse(input_text)
    top3 = [id_ for id_, _ in counts.most_common(3)]
    return top3[0] * top3[1] * top3[2]


if __name__ == "__main__":
    input_path = os.path.join(
        os.path.dirname(__file__), "..", "..", "..", "inputs", "day01", "puzzle_input.txt"
    )
    with open(input_path) as f:
        text = f.read()
    print("part1:", solve_most_common(text))
    print("part2:", solve_least_common(text))
