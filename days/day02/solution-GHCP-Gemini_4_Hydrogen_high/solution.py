from collections import Counter
from pathlib import Path

COLORS = "roygbv"
COLOR_INDEX = {c: i for i, c in enumerate(COLORS)}


def solve_part1(program: str) -> int:
    program = program.strip()
    pos = 0  # starts at 'r'
    total_distance = 0
    n = len(COLORS)
    for ch in program:
        target = COLOR_INDEX[ch]
        step = (target - pos) % n
        if step == 0:
            step = n
        total_distance += step
        pos = target
    return total_distance


def solve_part2(program: str) -> int:
    counts = Counter(program.strip())
    total_chars = sum(counts.values())
    pos = 0  # starts at 'r'
    total_distance = 0
    n = len(COLORS)

    for _ in range(total_chars):
        for step in range(n, 0, -1):
            target = (pos + step) % n
            ch = COLORS[target]
            if counts[ch] > 0:
                counts[ch] -= 1
                total_distance += step
                pos = target
                break

    return total_distance


def run_tests() -> None:
    assert solve_part1("obbvb") == 16
    assert solve_part1("roygbv") == 11
    assert solve_part1("vbgyor") == 30
    assert solve_part1("vvvvvv") == 35

    assert solve_part2("rybryb") == 32
    assert solve_part2("vrvbvg") == 33
    assert solve_part2("groovyyoyo") == 55
    assert solve_part2("roygbvroygbvroygbv") == 103


def main() -> None:
    run_tests()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day02" / "puzzle_input.txt"
    data = input_path.read_text().strip()
    print(f"Part 1: {solve_part1(data)}")
    print(f"Part 2: {solve_part2(data)}")


if __name__ == "__main__":
    main()
