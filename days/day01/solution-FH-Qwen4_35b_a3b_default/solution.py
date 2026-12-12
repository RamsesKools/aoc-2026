"""Day 1: Dusty Shed - Part One (three most common IDs) and Part Two
(three least common IDs), multiplied together.

Run with:
    uv run python days/day01/solution-FH-Qwen4_35b_a3b_default/solution.py
    uv run python days/day01/solution-FH-Qwen4_35b_a3b_default/solution.py part2
"""

import sys
from collections import Counter
from pathlib import Path

INPUT = Path(__file__).resolve().parents[3] / "inputs" / "day01" / "puzzle_input.txt"

EXAMPLE = """57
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


def parse(text: str) -> list[int]:
    return [int(word) for word in text.split() if word.strip()]


def count(ids: list[int]) -> Counter:
    return Counter(ids)


def extremes(counts: Counter, n: int, largest: bool) -> list[int]:
    """The n IDs with the highest (or lowest) counts.

    Ties are broken by the smaller ID so the result is deterministic; on the
    puzzle input the boundary is not a tie anyway (see check_unambiguous).
    """
    key = (lambda kv: (-kv[1], kv[0])) if largest else (lambda kv: (kv[1], kv[0]))
    return [i for i, _ in sorted(counts.items(), key=key)[:n]]


def check_unambiguous(counts: Counter, boundary: int) -> None:
    """Report whether IDs sharing the deciding count also exist."""
    tied = sorted(i for i, c in counts.items() if c == boundary)
    if len(tied) > 1:
        print(f"  warning: {len(tied)} IDs tie at count {boundary}: {tied}")
    else:
        print(f"  boundary count {boundary} is unique to {tied[0]} (no tie)")


def main() -> None:
    part = sys.argv[1] if len(sys.argv) > 1 else "part1"
    path = Path(sys.argv[2]) if len(sys.argv) > 2 else INPUT

    # Both puzzle texts order the three IDs by descending count, so the order
    # of the printed IDs is not meaningful - only the set and the product are.
    example = parse(EXAMPLE)
    counts = count(example)
    assert sorted(extremes(counts, 3, largest=True)) == [43, 57, 76]
    assert extremes(counts, 3, largest=True) == [57, 43, 76]
    assert extremes(counts, 3, largest=False) == [55, 45, 78]
    top = extremes(counts, 3, largest=True)
    bottom = extremes(counts, 3, largest=False)
    assert top[0] * top[1] * top[2] == 186276, top
    assert bottom[0] * bottom[1] * bottom[2] == 193050, bottom

    ids = parse(path.read_text())
    counts = count(ids)
    print(f"{len(ids)} IDs, {len(counts)} distinct")

    ordered = extremes(counts, 3, largest=part == "part1")
    boundary = counts[ordered[-1]]
    check_unambiguous(counts, boundary)

    product = ordered[0] * ordered[1] * ordered[2]
    print(f"{part}: three {'most' if part == 'part1' else 'least'} common IDs = {ordered}")
    print(f"answer ({part}): {product}")


main()
