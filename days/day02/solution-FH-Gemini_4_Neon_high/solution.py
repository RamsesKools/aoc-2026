from collections import Counter
from pathlib import Path

COLORS = "roygbv"
COLOR_INDEX = {c: i for i, c in enumerate(COLORS)}


def solve_part1(program: str) -> int:
    pos = COLOR_INDEX["r"]
    total = 0
    for ch in program.strip():
        target = COLOR_INDEX[ch]
        step = (target - pos) % 6
        if step == 0:
            step = 6
        total += step
        pos = target
    return total


def rearrange_part2(program: str) -> str:
    counts = Counter(program.strip())
    pos = COLOR_INDEX["r"]
    rearranged: list[str] = []
    remaining = sum(counts.values())

    while remaining > 0:
        for step in (6, 5, 4, 3, 2, 1):
            target = (pos + step) % 6
            ch = COLORS[target]
            if counts[ch] > 0:
                rearranged.append(ch)
                counts[ch] -= 1
                remaining -= 1
                pos = target
                break

    return "".join(rearranged)


def solve_part2(program: str) -> int:
    return solve_part1(rearrange_part2(program))


def run_tests() -> None:
    assert solve_part1("obbvb") == 16
    assert solve_part1("roygbv") == 11
    assert solve_part1("vbgyor") == 30
    assert solve_part1("vvvvvv") == 35

    assert rearrange_part2("rybryb") == "rrbbyy"
    assert solve_part2("rybryb") == 32
    assert rearrange_part2("vrvbvg") == "rvvvbg"
    assert solve_part2("vrvbvg") == 33
    assert solve_part2("groovyyoyo") == 55
    assert solve_part2("roygbvroygbvroygbv") == 103


def main() -> None:
    run_tests()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day02" / "puzzle_input.txt"
    data = input_path.read_text().strip()
    assert all(ch in COLOR_INDEX for ch in data), f"Unexpected chars: {set(data) - set(COLOR_INDEX)}"
    counts = Counter(data)
    print(f"Input length: {len(data)}, counts: {dict(counts)}")
    print(f"Part 1: {solve_part1(data)}")
    print(f"Part 2: {solve_part2(data)}")


if __name__ == "__main__":
    main()
