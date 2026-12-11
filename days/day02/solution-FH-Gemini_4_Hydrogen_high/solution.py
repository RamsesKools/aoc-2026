from collections import Counter
from pathlib import Path

COLORS = "roygbv"
COLOR_IDX = {c: i for i, c in enumerate(COLORS)}


def solve_part1(program: str) -> int:
    pos = 0  # 'r'
    total = 0
    for ch in program.strip():
        target = COLOR_IDX[ch]
        dist = (target - pos - 1) % 6 + 1
        total += dist
        pos = target
    return total


def solve_part2(program: str) -> int:
    counts = Counter(program.strip())
    remaining = [counts[c] for c in COLORS]
    pos = 0  # 'r'
    total = 0
    n = sum(remaining)
    for _ in range(n):
        for dist in range(6, 0, -1):
            target = (pos + dist) % 6
            if remaining[target] > 0:
                remaining[target] -= 1
                total += dist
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
    program = input_path.read_text().strip()
    print("Part 1:", solve_part1(program))
    print("Part 2:", solve_part2(program))


if __name__ == "__main__":
    main()
