import sys
from collections import Counter
from math import prod
from pathlib import Path


def read_ids(text: str) -> list[str]:
    return [line.strip() for line in text.splitlines() if line.strip()]


def solve_part1(text: str) -> int:
    counts = Counter(read_ids(text))
    top = counts.most_common(3)
    return prod(int(item) for item, _ in top)


def solve_part2(text: str) -> int:
    counts = Counter(read_ids(text))
    bottom = sorted(counts.items(), key=lambda pair: (pair[1], int(pair[0])))[:3]
    return prod(int(item) for item, _ in bottom)


def main() -> None:
    if len(sys.argv) > 1:
        text = Path(sys.argv[1]).read_text()
    else:
        text = (Path(__file__).resolve().parents[3] / "inputs/day01/puzzle_input.txt").read_text()
    print("part1:", solve_part1(text))
    print("part2:", solve_part2(text))


if __name__ == "__main__":
    main()
