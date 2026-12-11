from collections import Counter
from collections.abc import Iterable
from math import prod
from pathlib import Path


def solve(ids: Iterable[int]) -> tuple[int, int]:
    ranked_ids = [crate_id for crate_id, _ in Counter(ids).most_common()]
    return prod(ranked_ids[:3]), prod(ranked_ids[-3:])


if __name__ == "__main__":
    input_path = Path(__file__).resolve().parents[3] / "inputs/day01/puzzle_input.txt"
    ids = map(int, input_path.read_text().split())
    part1, part2 = solve(ids)
    print(part1)
    print(part2)
