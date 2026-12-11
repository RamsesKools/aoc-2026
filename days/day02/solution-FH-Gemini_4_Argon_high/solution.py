from collections import Counter
from pathlib import Path

COLORS = "roygbv"
COLOR_TO_IDX = {c: i for i, c in enumerate(COLORS)}


def step_distance(cur: int, target: int) -> int:
    return (target - cur - 1) % 6 + 1


def solve_part1(program: str) -> int:
    cur = 0  # Starts at 'r'
    total_distance = 0
    for ch in program.strip():
        target = COLOR_TO_IDX[ch]
        total_distance += step_distance(cur, target)
        cur = target
    return total_distance


def solve_part2(program: str) -> int:
    counts = Counter(COLOR_TO_IDX[ch] for ch in program.strip())
    cur = 0  # Starts at 'r'
    total_distance = 0
    remaining = sum(counts.values())

    while remaining > 0:
        best_target = max(
            (color for color, count in counts.items() if count > 0),
            key=lambda target: step_distance(cur, target),
        )
        total_distance += step_distance(cur, best_target)
        counts[best_target] -= 1
        remaining -= 1
        cur = best_target

    return total_distance


def test_examples() -> None:
    assert solve_part1("obbvb") == 16
    assert solve_part1("roygbv") == 11
    assert solve_part1("vbgyor") == 30
    assert solve_part1("vvvvvv") == 35

    assert solve_part2("rybryb") == 32
    assert solve_part2("vrvbvg") == 33
    assert solve_part2("groovyyoyo") == 55
    assert solve_part2("roygbvroygbvroygbv") == 103


if __name__ == "__main__":
    test_examples()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day02" / "puzzle_input.txt"
    puzzle_input = input_path.read_text().strip()
    print(f"Part 1: {solve_part1(puzzle_input)}")
    print(f"Part 2: {solve_part2(puzzle_input)}")
