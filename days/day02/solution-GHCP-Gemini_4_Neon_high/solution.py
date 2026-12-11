from collections import Counter
from pathlib import Path

COLORS = "roygbv"
COLOR_INDEX = {color: i for i, color in enumerate(COLORS)}
INPUT_PATH = Path(__file__).resolve().parents[3] / "inputs" / "day02" / "puzzle_input.txt"


def part1(program: str) -> int:
    pos = COLOR_INDEX["r"]
    total = 0
    for ch in program.strip():
        target = COLOR_INDEX[ch]
        dist = (target - pos - 1) % len(COLORS) + 1
        total += dist
        pos = target
    return total


def rearrange_part2(program: str) -> str:
    counts = Counter(program.strip())
    pos = COLOR_INDEX["r"]
    n = len(COLORS)
    out: list[str] = []
    remaining = sum(counts.values())
    for _ in range(remaining):
        for dist in range(n, 0, -1):
            candidate = COLORS[(pos + dist) % n]
            if counts[candidate] > 0:
                counts[candidate] -= 1
                out.append(candidate)
                pos = (pos + dist) % n
                break
    return "".join(out)


def part2(program: str) -> int:
    return part1(rearrange_part2(program))


def _test() -> None:
    assert part1("obbvb") == 16
    assert part1("roygbv") == 11
    assert part1("vbgyor") == 30
    assert part1("vvvvvv") == 35

    assert rearrange_part2("rybryb") == "rrbbyy"
    assert part2("rybryb") == 32
    assert rearrange_part2("vrvbvg") == "rvvvbg"
    assert part2("vrvbvg") == 33
    assert part2("groovyyoyo") == 55
    assert part2("roygbvroygbvroygbv") == 103


def main() -> None:
    _test()
    program = INPUT_PATH.read_text().strip()
    print(f"Part 1: {part1(program)}")
    print(f"Part 2: {part2(program)}")


if __name__ == "__main__":
    main()
