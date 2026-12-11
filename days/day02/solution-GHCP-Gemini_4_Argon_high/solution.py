from pathlib import Path

COLORS = "roygbv"
COLOR_IDX = {c: i for i, c in enumerate(COLORS)}


def solve_part1(program: str) -> int:
    curr = COLOR_IDX["r"]
    total_distance = 0
    for ch in program.strip():
        target = COLOR_IDX[ch]
        total_distance += ((target - curr - 1) % 6) + 1
        curr = target
    return total_distance


def solve_part2(program: str) -> int:
    counts = [0] * 6
    for ch in program.strip():
        counts[COLOR_IDX[ch]] += 1

    curr = COLOR_IDX["r"]
    total_distance = 0
    remaining = sum(counts)

    while remaining > 0:
        best_target = max(
            (c for c in range(6) if counts[c] > 0),
            key=lambda c: ((c - curr - 1) % 6) + 1,
        )
        total_distance += ((best_target - curr - 1) % 6) + 1
        counts[best_target] -= 1
        remaining -= 1
        curr = best_target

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


def main() -> None:
    test_examples()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day02" / "puzzle_input.txt"
    program = input_path.read_text(encoding="utf-8").strip()
    print(f"Part 1: {solve_part1(program)}")
    print(f"Part 2: {solve_part2(program)}")


if __name__ == "__main__":
    main()
