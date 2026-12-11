from collections import Counter
from pathlib import Path

COLORS = "roygbv"
COLOR_IDX = {c: i for i, c in enumerate(COLORS)}


def solve_part1(program: str) -> int:
    pos = 0
    total = 0
    for ch in program.strip():
        target = COLOR_IDX[ch]
        dist = (target - pos) % 6
        if dist == 0:
            dist = 6
        total += dist
        pos = target
    return total


def solve_part2(program: str) -> int:
    counts = Counter(program.strip())
    pos = 0
    total = 0
    remaining = sum(counts.values())
    while remaining > 0:
        for dist in range(6, 0, -1):
            target = (pos + dist) % 6
            ch = COLORS[target]
            if counts[ch] > 0:
                total += dist
                counts[ch] -= 1
                remaining -= 1
                pos = target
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

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day02" / "puzzle_input.txt"
    data = input_path.read_text().strip()
    print(f"Part 1: {solve_part1(data)}")
    print(f"Part 2: {solve_part2(data)}")


if __name__ == "__main__":
    main()
