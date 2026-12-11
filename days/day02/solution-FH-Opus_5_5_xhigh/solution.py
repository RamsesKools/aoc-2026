"""Advent of Code 2026 day 2: Fulminating Farmland."""

from pathlib import Path

COLORS = "roygbv"
INPUT = Path(__file__).resolve().parents[3] / "inputs" / "day02" / "puzzle_input.txt"


def part1(program: str) -> int:
    pos = 0  # index into COLORS; robot starts at red
    total = 0
    for ch in program.strip():
        target = COLORS.index(ch)
        dist = (target - pos - 1) % 6 + 1  # always move forward at least 1
        total += dist
        pos = target
    return total


def part2(program: str) -> int:
    counts = [0] * 6
    for ch in program.strip():
        counts[COLORS.index(ch)] += 1
    pos = 0  # robot starts at red
    total = 0
    for _ in range(sum(counts)):
        # greedy: pick the remaining color giving the largest move
        target = max(
            (c for c in range(6) if counts[c]),
            key=lambda c: (c - pos - 1) % 6 + 1,
        )
        total += (target - pos - 1) % 6 + 1
        counts[target] -= 1
        pos = target
    return total


def tests() -> None:
    assert part1("obbvb") == 16
    assert part1("roygbv") == 11
    assert part1("vbgyor") == 30
    assert part1("vvvvvv") == 35
    assert part2("rybryb") == 32
    assert part2("vrvbvg") == 33
    assert part2("groovyyoyo") == 55
    assert part2("roygbvroygbvroygbv") == 103


if __name__ == "__main__":
    tests()
    data = INPUT.read_text()
    print("Part 1:", part1(data))
    print("Part 2:", part2(data))
