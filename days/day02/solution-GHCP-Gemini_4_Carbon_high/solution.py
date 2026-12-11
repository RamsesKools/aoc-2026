from pathlib import Path

WAYPOINTS = "roygbv"
COLOR_INDEX = {c: i for i, c in enumerate(WAYPOINTS)}


def solve_part1(program: str) -> int:
    program = program.strip()
    cur = 0  # Starts at red ('r')
    total = 0
    for ch in program:
        nxt = COLOR_INDEX[ch]
        total += (nxt - cur - 1) % 6 + 1
        cur = nxt
    return total


def _simulate_part1(program: str) -> int:
    idx = 0
    for ch in program.strip():
        idx += 1
        while WAYPOINTS[idx % 6] != ch:
            idx += 1
    return idx


def solve_part2(program: str) -> int:
    program = program.strip()
    counts = [0] * 6
    for ch in program:
        counts[COLOR_INDEX[ch]] += 1

    cur = 0
    total = 0
    for _ in range(len(program)):
        best_color = max(
            (c for c in range(6) if counts[c] > 0),
            key=lambda c: (c - cur - 1) % 6 + 1,
        )
        total += (best_color - cur - 1) % 6 + 1
        counts[best_color] -= 1
        cur = best_color
    return total


def _rearranged_part2(program: str) -> int:
    program = program.strip()
    rearranged = "".join(ch * program.count(ch) for ch in "rvbgyo")
    return solve_part1(rearranged)


def run_tests() -> None:
    part1_examples = [
        ("obbvb", 16),
        ("roygbv", 11),
        ("vbgyor", 30),
        ("vvvvvv", 35),
    ]
    for prog, expected in part1_examples:
        got = solve_part1(prog)
        sim = _simulate_part1(prog)
        assert got == expected == sim, f"Part 1 failed for {prog!r}: got={got}, sim={sim}, expected={expected}"

    part2_examples = [
        ("rybryb", 32),
        ("vrvbvg", 33),
        ("groovyyoyo", 55),
        ("roygbvroygbvroygbv", 103),
    ]
    for prog, expected in part2_examples:
        got = solve_part2(prog)
        rearr = _rearranged_part2(prog)
        assert got == expected == rearr, f"Part 2 failed for {prog!r}: got={got}, rearr={rearr}, expected={expected}"


def main() -> None:
    run_tests()
    repo_root = Path(__file__).resolve().parents[3]
    input_path = repo_root / "inputs" / "day02" / "puzzle_input.txt"
    program = input_path.read_text(encoding="utf-8").strip()
    assert set(program) <= set(WAYPOINTS), f"Unexpected chars: {set(program) - set(WAYPOINTS)}"

    part1 = solve_part1(program)
    assert part1 == _simulate_part1(program)

    part2 = solve_part2(program)
    assert part2 == _rearranged_part2(program)

    print(f"Part 1: {part1}")
    print(f"Part 2: {part2}")


if __name__ == "__main__":
    main()
