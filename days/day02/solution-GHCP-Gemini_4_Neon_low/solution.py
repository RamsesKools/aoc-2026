from pathlib import Path

COLORS = {c: i for i, c in enumerate("roygbv")}


def solve_part1(program: str) -> int:
    cur = 0
    total = 0
    for ch in program.strip():
        target = COLORS[ch]
        total += ((target - cur - 1) % 6) + 1
        cur = target
    return total


def solve_part2(program: str) -> int:
    counts = [0] * 6
    for ch in program.strip():
        counts[COLORS[ch]] += 1

    cur = 0
    total = 0
    remaining = sum(counts)
    while remaining > 0:
        for d in range(6, 0, -1):
            target = (cur + d) % 6
            if counts[target] > 0:
                total += d
                counts[target] -= 1
                cur = target
                remaining -= 1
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
    print(f"Part 1: {solve_part1(program)}")
    print(f"Part 2: {solve_part2(program)}")


if __name__ == "__main__":
    main()
