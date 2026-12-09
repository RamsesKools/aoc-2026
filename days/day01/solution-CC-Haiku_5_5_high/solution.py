"""Day 1: multiply the IDs that appear most (part one) or least (part two) often."""

from collections import Counter
from pathlib import Path

INPUT_PATH = Path(__file__).resolve().parents[3] / "inputs" / "day01" / "puzzle_input.txt"


def _product(ids: list[str]) -> int:
    result = 1
    for item_id in ids:
        result *= int(item_id)
    return result


def solve_most_common(text: str) -> int:
    """Part one: product of the three most common IDs."""
    counts = Counter(text.split())
    return _product([item_id for item_id, _ in counts.most_common(3)])


def solve_least_common(text: str) -> int:
    """Part two: product of the three least common IDs."""
    counts = Counter(text.split())
    ordered = sorted(counts.items(), key=lambda kv: kv[1])
    return _product([item_id for item_id, _ in ordered[:3]])


def main() -> None:
    text = INPUT_PATH.read_text()
    print("part one:", solve_most_common(text))
    print("part two:", solve_least_common(text))


if __name__ == "__main__":
    main()
