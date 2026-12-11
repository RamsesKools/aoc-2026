from collections import Counter
from pathlib import Path

COLORS = "roygbv"
COLOR_INDEX = {c: i for i, c in enumerate(COLORS)}


def step_distance(pos: int, target: int) -> int:
    dist = (target - pos) % 6
    return 6 if dist == 0 else dist


def solve_part1(program: str) -> int:
    pos = 0  # starts at 'r' (index 0)
    total = 0
    for ch in program.strip():
        target = COLOR_INDEX[ch]
        total += step_distance(pos, target)
        pos = target
    return total


def solve_part2(program: str) -> int:
    counts = Counter(COLOR_INDEX[ch] for ch in program.strip())
    pos = 0  # starts at 'r' (index 0)
    total = 0
    remaining = sum(counts.values())
    for _ in range(remaining):
        # Pick available target color that maximizes step_distance(pos, target).
        # Note: all 6 colors give distinct distances {1, 2, 3, 4, 5, 6} from any pos!
        best_target = max(
            (t for t, c in counts.items() if c > 0),
            key=lambda t: step_distance(pos, t),
        )
        total += step_distance(pos, best_target)
        counts[best_target] -= 1
        pos = best_target
    return total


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
    program = input_path.read_text().strip()
    print(f"Part 1: {solve_part1(program)}")
    print(f"Part 2: {solve_part2(program)}")
