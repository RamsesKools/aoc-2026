"""Advent of Code 2026, day 2: Fulminating Farmland."""

from pathlib import Path

COLORS = "roygbv"
INPUT = Path(__file__).resolve().parents[3] / "inputs" / "day02" / "puzzle_input.txt"


def part1(program: str) -> int:
    pos = 0  # starts at red
    total = 0
    for ch in program.strip():
        target = COLORS.index(ch)
        step = (target - pos - 1) % 6 + 1
        total += step
        pos = target
    return total


def part2(program: str) -> int:
    counts = [0] * 6
    for ch in program.strip():
        counts[COLORS.index(ch)] += 1
    pos = 0  # starts at red
    total = 0
    for _ in range(sum(counts)):
        # Prefer the same colour (distance 6), then the one just behind (5), ...
        for back in range(6):
            target = (pos - back) % 6
            if counts[target]:
                break
        counts[target] -= 1
        total += (target - pos - 1) % 6 + 1
        pos = target
    return total


def run_tests() -> None:
    examples = {"obbvb": 16, "roygbv": 11, "vbgyor": 30, "vvvvvv": 35}
    for program, expected in examples.items():
        got = part1(program)
        assert got == expected, f"part1({program!r}) = {got}, expected {expected}"
    examples2 = {
        "rybryb": 32,
        "rrbbyy": 32,
        "vrvbvg": 33,
        "groovyyoyo": 55,
        "roygbvroygbvroygbv": 103,
    }
    for program, expected in examples2.items():
        got = part2(program)
        assert got == expected, f"part2({program!r}) = {got}, expected {expected}"
    assert part1("rrbbyy") == 32 and part1("rvvvbg") == 33
    print("Examples OK")


def main() -> None:
    run_tests()
    program = INPUT.read_text()
    print("Part 1:", part1(program))
    print("Part 2:", part2(program))


if __name__ == "__main__":
    main()
