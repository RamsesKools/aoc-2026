from collections import Counter
from math import prod
from pathlib import Path


def solve(text: str, *, most_common: bool = True) -> int:
    counts = Counter(map(int, text.split()))
    ordered = counts.most_common() if most_common else counts.most_common()[::-1]
    selected = ordered[:3]
    if len(selected) < 3:
        raise ValueError("expected at least three IDs")
    return prod(identifier for identifier, _ in selected)


if __name__ == "__main__":
    input_path = Path(__file__).resolve().parents[3] / "inputs/day01/puzzle_input.txt"
    print(solve(input_path.read_text(), most_common=False))
