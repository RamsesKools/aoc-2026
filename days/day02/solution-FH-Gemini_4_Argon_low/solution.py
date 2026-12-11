from collections import Counter
from pathlib import Path

COLORS = "roygbv"
COLOR_TO_IDX = {c: i for i, c in enumerate(COLORS)}


def solve_part1(program: str) -> int:
    program = program.strip()
    cur = 0  # Starts at 'r' (index 0)
    total_distance = 0
    for ch in program:
        target = COLOR_TO_IDX[ch]
        dist = (target - cur) % 6
        if dist == 0:
            dist = 6
        total_distance += dist
        cur = target
    return total_distance


def solve_part2(program: str) -> int:
    program = program.strip()
    counts = Counter(COLOR_TO_IDX[ch] for ch in program)
    cur = 0  # Starts at 'r' (index 0)
    total_distance = 0
    for _ in range(len(program)):
        # Try distances from 6 down to 1
        for dist in range(6, 0, -1):
            target = (cur + dist) % 6
            if counts[target] > 0:
                counts[target] -= 1
                total_distance += dist
                cur = target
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


if __name__ == "__main__":
    run_tests()
    input_path = Path("inputs/day02/puzzle_input.txt")
    puzzle_input = input_path.read_text().strip()
    print(f"Part 1: {solve_part1(puzzle_input)}")
    print(f"Part 2: {solve_part2(puzzle_input)}")
