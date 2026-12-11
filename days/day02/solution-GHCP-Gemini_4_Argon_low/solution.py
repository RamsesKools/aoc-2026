from collections import Counter
from pathlib import Path

COLORS = "roygbv"
COLOR_IDX = {c: i for i, c in enumerate(COLORS)}


def solve_part1(program: str) -> int:
    pos = 0  # Starts at red ('r' = 0)
    total = 0
    for ch in program.strip():
        if ch not in COLOR_IDX:
            continue
        target = COLOR_IDX[ch]
        dist = (target - pos) % 6
        if dist == 0:
            dist = 6
        total += dist
        pos = target
    return total


def solve_part2(program: str) -> int:
    counts = Counter(ch for ch in program.strip() if ch in COLOR_IDX)
    pos = 0
    total = 0
    steps = sum(counts.values())
    for _ in range(steps):
        best_dist = -1
        best_ch = ""
        best_target = -1
        for ch, cnt in counts.items():
            if cnt > 0:
                target = COLOR_IDX[ch]
                dist = (target - pos) % 6 or 6
                if dist > best_dist:
                    best_dist = dist
                    best_ch = ch
                    best_target = target
        counts[best_ch] -= 1
        total += best_dist
        pos = best_target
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
