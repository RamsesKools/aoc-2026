from collections import Counter
from pathlib import Path

COLORS = {c: i for i, c in enumerate("roygbv")}


def solve_part1(program: str) -> int:
    program = program.strip()
    cur = 0
    total = 0
    for ch in program:
        nxt = COLORS[ch]
        dist = (nxt - cur) % 6
        if dist == 0:
            dist = 6
        total += dist
        cur = nxt
    return total


def solve_part2(program: str) -> int:
    program = program.strip()
    counts = Counter(COLORS[ch] for ch in program)
    cur = 0
    total = 0
    for _ in range(len(program)):
        for dist in range(6, 0, -1):
            nxt = (cur + dist) % 6
            if counts[nxt] > 0:
                counts[nxt] -= 1
                total += dist
                cur = nxt
                break
    return total


def main() -> None:
    assert solve_part1("obbvb") == 16
    assert solve_part1("roygbv") == 11
    assert solve_part1("vbgyor") == 30
    assert solve_part1("vvvvvv") == 35

    assert solve_part2("rybryb") == 32
    assert solve_part2("vrvbvg") == 33
    assert solve_part2("groovyyoyo") == 55
    assert solve_part2("roygbvroygbvroygbv") == 103

    puzzle_input = Path("inputs/day02/puzzle_input.txt").read_text().strip()
    print("Part 1:", solve_part1(puzzle_input))
    print("Part 2:", solve_part2(puzzle_input))


if __name__ == "__main__":
    main()
