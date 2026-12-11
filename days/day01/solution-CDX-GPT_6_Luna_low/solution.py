from collections import Counter
from pathlib import Path


def solve(text: str) -> int:
    ids = [int(line) for line in text.split()]
    most_common = Counter(ids).most_common(3)
    if len(most_common) < 3:
        raise ValueError("The input must contain at least three distinct IDs.")
    product = 1
    for item_id, _count in most_common:
        product *= item_id
    return product


def solve_part2(text: str) -> int:
    counts = Counter(int(line) for line in text.split())
    if len(counts) < 3:
        raise ValueError("The input must contain at least three distinct IDs.")
    least_common = sorted(counts.items(), key=lambda item: item[1])[:3]
    product = 1
    for item_id, _count in least_common:
        product *= item_id
    return product


def main() -> None:
    input_path = Path(__file__).resolve().parents[3] / "inputs/day01/puzzle_input.txt"
    print(solve_part2(input_path.read_text()))


if __name__ == "__main__":
    main()
