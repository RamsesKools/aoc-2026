from math import isqrt
from pathlib import Path


def parse_input(text: str) -> tuple[str, int, int]:
    lines = {}
    for line in text.strip().splitlines():
        if ":" in line:
            key, val = line.split(":", 1)
            lines[key.strip()] = val.strip()
    seed = lines["Seed"]
    start = int(lines["Password start"])
    length = int(lines["Password length"])
    return seed, start, length


def solve_part1_simulate(seed: str, start: int, length: int) -> str:
    required_len = start - 1 + length
    s = seed
    n = 1
    while len(s) < required_len:
        chunk = s[n - 1 : 2 * n - 1]
        assert len(chunk) == n, f"Step {n}: expected {n} chars, got {len(chunk)}"
        s += chunk[::-1]
        n += 1
    return s[start - 1 : start - 1 + length]


def char_at_zero_based(seed: str, idx: int) -> str:
    l0 = len(seed)
    while idx >= l0:
        # Find step N >= 1 such that l0 + (N - 1) * N // 2 <= idx < l0 + N * (N + 1) // 2
        offset = idx - l0
        # (N - 1) * N <= 2 * offset < N * (N + 1)
        # Complete the square: (2N - 1)^2 <= 8 * offset + 1 < (2N + 1)^2
        n = (isqrt(8 * offset + 1) + 1) // 2
        s_n = l0 + (n - 1) * n // 2
        assert s_n <= idx < s_n + n
        k = idx - s_n
        idx = (2 * n - 2) - k
    return seed[idx]


PART2_OFFSET = 100_000_000_000_000


def solve_direct(seed: str, start: int, length: int) -> str:
    return "".join(char_at_zero_based(seed, i) for i in range(start - 1, start - 1 + length))


def verify_examples() -> None:
    example_input = """\
Seed: abcde
Password start: 60
Password length: 8
"""
    seed, start, length = parse_input(example_input)
    ans_sim = solve_part1_simulate(seed, start, length)
    ans_dir = solve_direct(seed, start, length)
    assert ans_sim == "dceacbed", f"Expected dceacbed, got {ans_sim}"
    assert ans_dir == "dceacbed", f"Expected dceacbed, got {ans_dir}"

    expected_step11 = "abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeacc"
    assert solve_part1_simulate("abcde", 1, len(expected_step11)) == expected_step11
    assert solve_direct("abcde", 1, len(expected_step11)) == expected_step11

    ans_p2_example = solve_direct(seed, start + PART2_OFFSET, length)
    assert ans_p2_example == "edebcaac", f"Expected edebcaac, got {ans_p2_example}"


def main() -> None:
    verify_examples()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day08" / "puzzle_input.txt"
    seed, start, length = parse_input(input_path.read_text())

    # Cross-check direct lookup against full simulation across the first 50,000 characters
    sim_prefix = solve_part1_simulate(seed, 1, 50_000)
    assert sim_prefix == solve_direct(seed, 1, 50_000)

    part1 = solve_part1_simulate(seed, start, length)
    assert part1 == solve_direct(seed, start, length)
    part2 = solve_direct(seed, start + PART2_OFFSET, length)

    print(f"Part 1: {part1}")
    print(f"Part 2: {part2}")


if __name__ == "__main__":
    main()
