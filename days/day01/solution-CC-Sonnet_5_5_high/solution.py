from collections import Counter
from math import prod
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

EXAMPLE = """57 57 55 57 76 78 57 45 43 78 43 76 43 78 57 45 57 76 43 43 76""".split()


def top_three(ids: list[str]) -> list[tuple[int, int]]:
    ranked = Counter(int(i) for i in ids).most_common(4)
    # Fail loudly if the third place is tied with the fourth: the puzzle is ambiguous then.
    if len(ranked) > 3 and ranked[2][1] == ranked[3][1]:
        raise ValueError(f"tie for third place: {ranked}")
    return ranked[:3]


def part1(ids: list[str]) -> int:
    return prod(i for i, _ in top_three(ids))


def bottom_three(ids: list[str]) -> list[tuple[int, int]]:
    ranked = Counter(int(i) for i in ids).most_common()[::-1]
    # Fail loudly if third-least is tied with the fourth-least: the puzzle is ambiguous then.
    if len(ranked) > 3 and ranked[2][1] == ranked[3][1]:
        raise ValueError(f"tie for third least common: {ranked[:5]}")
    return ranked[:3]


def part2(ids: list[str]) -> int:
    return prod(i for i, _ in bottom_three(ids))


def main() -> None:
    assert part1(EXAMPLE) == 186276
    assert part2(EXAMPLE) == 193050
    ids = (ROOT / "inputs/day01/puzzle_input.txt").read_text().split()
    print("top three (id, count):", top_three(ids))
    print("Part 1:", part1(ids))
    print("bottom three (id, count):", bottom_three(ids))
    print("Part 2:", part2(ids))


if __name__ == "__main__":
    main()
