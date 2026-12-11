import sys
from pathlib import Path

COLORS = "roygbv"


def part1(program: str) -> int:
    pos = 0
    total = 0
    for c in program.strip():
        t = COLORS.index(c)
        d = (t - pos) % 6 or 6
        total += d
        pos = t
    return total


def part2(program: str) -> int:
    counts = [0] * 6
    for c in program.strip():
        counts[COLORS.index(c)] += 1
    pos = 0
    total = 0
    for _ in range(sum(counts)):
        for d in range(6, 0, -1):
            t = (pos + d) % 6
            if counts[t]:
                counts[t] -= 1
                total += d
                pos = t
                break
    return total


if __name__ == "__main__":
    assert part1("obbvb") == 16
    assert part1("roygbv") == 11
    assert part1("vbgyor") == 30
    assert part1("vvvvvv") == 35
    assert part2("rybryb") == 32
    assert part2("vrvbvg") == 33
    assert part2("groovyyoyo") == 55
    assert part2("roygbvroygbvroygbv") == 103
    p = Path(__file__).resolve().parents[3] / "inputs/day02/puzzle_input.txt"
    print(part1(p.read_text()))
    print(part2(p.read_text()))
