from pathlib import Path

COLORS = "roygbv"
ROOT = Path(__file__).resolve().parents[3]


def part1(program: str) -> int:
    pos = 0
    total = 0
    for c in program.strip():
        target = COLORS.index(c)
        dist = (target - pos) % 6 or 6
        total += dist
        pos = target
    return total


def part2(program: str) -> int:
    counts = [0] * 6
    for c in program.strip():
        counts[COLORS.index(c)] += 1
    pos = 0
    total = 0
    for _ in range(sum(counts)):
        # Distances to the six colors are all distinct, so the greedy choice is unique.
        target = max(
            (i for i in range(6) if counts[i]),
            key=lambda i: (i - pos) % 6 or 6,
        )
        total += (target - pos) % 6 or 6
        counts[target] -= 1
        pos = target
    return total


def test() -> None:
    assert part1("obbvb") == 16
    assert part1("roygbv") == 11
    assert part1("vbgyor") == 30
    assert part1("vvvvvv") == 35
    assert part2("rybryb") == 32
    assert part2("vrvbvg") == 33
    assert part2("groovyyoyo") == 55
    assert part2("roygbvroygbvroygbv") == 103


if __name__ == "__main__":
    test()
    text = (ROOT / "inputs" / "day02" / "puzzle_input.txt").read_text()
    print("Part 1:", part1(text))
    print("Part 2:", part2(text))
