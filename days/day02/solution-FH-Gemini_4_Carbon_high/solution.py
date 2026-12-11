from collections import Counter
from pathlib import Path

COLORS = "roygbv"
COLOR_INDEX = {c: i for i, c in enumerate(COLORS)}


def solve_part1(program: str) -> int:
    pos = 0  # Starts at red ('r', index 0)
    total_distance = 0
    for ch in program.strip():
        target = COLOR_INDEX[ch]
        step = (target - pos - 1) % 6 + 1
        total_distance += step
        pos = target
    return total_distance


def rearrange_greedy(program: str) -> str:
    counts = Counter(program.strip())
    pos = 0
    out: list[str] = []
    remaining = sum(counts.values())
    while remaining > 0:
        # Pick available color maximizing distance (target - pos - 1) % 6 + 1
        best_color = max(
            (c for c, cnt in counts.items() if cnt > 0),
            key=lambda c: (COLOR_INDEX[c] - pos - 1) % 6 + 1,
        )
        out.append(best_color)
        counts[best_color] -= 1
        pos = COLOR_INDEX[best_color]
        remaining -= 1
    return "".join(out)


def solve_part2(program: str) -> int:
    rearranged = rearrange_greedy(program)
    return solve_part1(rearranged)


def _check_examples() -> None:
    part1_examples = [
        ("obbvb", 16),
        ("roygbv", 11),
        ("vbgyor", 30),
        ("vvvvvv", 35),
    ]
    for prog, expected in part1_examples:
        got = solve_part1(prog)
        assert got == expected, f"Part 1 failed for {prog!r}: expected {expected}, got {got}"

    part2_examples = [
        ("rybryb", 32),
        ("vrvbvg", 33),
        ("groovyyoyo", 55),
        ("roygbvroygbvroygbv", 103),
    ]
    for prog, expected in part2_examples:
        got = solve_part2(prog)
        assert got == expected, f"Part 2 failed for {prog!r}: expected {expected}, got {got}"


def main() -> None:
    _check_examples()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day02" / "puzzle_input.txt"
    program = input_path.read_text().strip()
    print(f"Part 1: {solve_part1(program)}")
    print(f"Part 2: {solve_part2(program)}")


if __name__ == "__main__":
    main()
