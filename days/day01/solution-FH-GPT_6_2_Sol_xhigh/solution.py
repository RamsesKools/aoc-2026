from collections import Counter
from collections.abc import Iterable
from math import prod
from pathlib import Path


def solve(ids: Iterable[int]) -> tuple[int, int]:
    ranked = Counter(ids).most_common()
    most_common_product = prod(item_id for item_id, _ in ranked[:3])
    least_common_product = prod(item_id for item_id, _ in ranked[-3:])
    return most_common_product, least_common_product


if __name__ == "__main__":
    input_path = Path("inputs/day01/puzzle_input.txt")
    for answer in solve(map(int, input_path.read_text(encoding="utf-8").split())):
        print(answer)
