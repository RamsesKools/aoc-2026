from collections import Counter
from pathlib import Path

COLORS = "roygbv"
COLOR_IDX = {c: i for i, c in enumerate(COLORS)}


def step_distance(cur: int, nxt: int) -> int:
    return (nxt - cur - 1) % 6 + 1


def solve_part1(program: str) -> int:
    cur = COLOR_IDX["r"]
    total_distance = 0
    for ch in program.strip():
        nxt = COLOR_IDX[ch]
        total_distance += step_distance(cur, nxt)
        cur = nxt
    return total_distance


def solve_part2(program: str) -> int:
    counts = Counter(program.strip())
    cur = COLOR_IDX["r"]
    total_distance = 0
    total_steps = sum(counts.values())

    for _ in range(total_steps):
        best_ch = max(
            (ch for ch, cnt in counts.items() if cnt > 0),
            key=lambda ch: step_distance(cur, COLOR_IDX[ch]),
        )
        nxt = COLOR_IDX[best_ch]
        total_distance += step_distance(cur, nxt)
        cur = nxt
        counts[best_ch] -= 1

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
    program = input_path.read_text().strip()
    print(f"Part 1: {solve_part1(program)}")
    print(f"Part 2: {solve_part2(program)}")


if __name__ == "__main__":
    main()
