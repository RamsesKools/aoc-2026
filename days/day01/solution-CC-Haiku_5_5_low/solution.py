from collections import Counter
from math import prod
from pathlib import Path

INPUT = Path(__file__).resolve().parents[3] / "inputs" / "day01" / "puzzle_input.txt"


def ids_by_count(text: str) -> list[tuple[str, int]]:
    ids = [line.strip() for line in text.splitlines() if line.strip()]
    return sorted(Counter(ids).items(), key=lambda kv: (kv[1], int(kv[0])))


def part1(text: str) -> int:
    top = sorted(ids_by_count(text), key=lambda kv: (-kv[1], int(kv[0])))[:3]
    return prod(int(id_) for id_, _ in top)


def part2(text: str) -> int:
    least = ids_by_count(text)[:3]
    return prod(int(id_) for id_, _ in least)


if __name__ == "__main__":
    text = INPUT.read_text()
    print("part1:", part1(text))
    print("part2:", part2(text))
