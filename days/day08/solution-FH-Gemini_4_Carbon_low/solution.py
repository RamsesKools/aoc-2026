import math
from pathlib import Path

PART2_OFFSET = 100_000_000_000_000


def parse_input(text: str) -> tuple[str, int, int]:
    lines = [line.strip() for line in text.strip().splitlines() if line.strip()]
    seed = ""
    start = 0
    length = 0
    for line in lines:
        key, val = line.split(":", 1)
        key = key.strip()
        val = val.strip()
        if key == "Seed":
            seed = val
        elif key == "Password start":
            start = int(val)
        elif key == "Password length":
            length = int(val)
    return seed, start, length


def char_at(seed: str, pos: int) -> str:
    """Return the 1-indexed character at position `pos` in the infinite extended string."""
    l0 = len(seed)
    while pos > l0:
        # Find step n >= 1 such that L_{n-1} < pos <= L_n,
        # where L_m = l0 + m * (m + 1) // 2.
        # Equivalent to: (n - 1) * n // 2 < pos - l0 <= n * (n + 1) // 2.
        rem = pos - l0
        # Solve n*(n+1)/2 >= rem  =>  n^2 + n - 2*rem >= 0
        # Using integer isqrt: (2n + 1)^2 >= 8*rem + 1
        n = (math.isqrt(8 * rem - 7) + 1) // 2
        prev_len = l0 + (n - 1) * n // 2
        curr_len = prev_len + n
        assert prev_len < pos <= curr_len, f"Bad step n={n} for pos={pos}, l0={l0}"
        k = pos - prev_len  # 1 <= k <= n
        pos = 2 * n - k
    return seed[pos - 1]


def solve(seed: str, start: int, length: int) -> str:
    return "".join(char_at(seed, start + i) for i in range(length))


def test_examples() -> None:
    example = """\
Seed: abcde
Password start: 60
Password length: 8
"""
    seed, start, length = parse_input(example)

    # Cross-check first 500 chars against brute force
    s = list(seed)
    step = 1
    while len(s) < 500:
        chunk = s[step - 1 : 2 * step - 1]
        s.extend(reversed(chunk))
        step += 1
    for idx, ch in enumerate(s, start=1):
        got = char_at(seed, idx)
        assert got == ch, f"Mismatch at {idx}: expected {ch}, got {got}"

    ans1 = solve(seed, start, length)
    assert ans1 == "dceacbed", f"Part 1 example: expected dceacbed, got {ans1}"

    ans2 = solve(seed, start + PART2_OFFSET, length)
    assert ans2 == "edebcaac", f"Part 2 example: expected edebcaac, got {ans2}"


def main() -> None:
    test_examples()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day08" / "puzzle_input.txt"
    text = input_path.read_text()
    seed, start, length = parse_input(text)
    part1 = solve(seed, start, length)
    part2 = solve(seed, start + PART2_OFFSET, length)
    print(f"Part 1: {part1}")
    print(f"Part 2: {part2}")


if __name__ == "__main__":
    main()
