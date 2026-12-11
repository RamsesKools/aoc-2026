import math
from pathlib import Path


def parse_input(text: str) -> tuple[str, int, int]:
    seed = ""
    start = 0
    length = 0
    for line in text.strip().splitlines():
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if key == "Seed":
            seed = value
        elif key == "Password start":
            start = int(value)
        elif key == "Password length":
            length = int(value)
    return seed, start, length


def char_at(seed: str, pos: int) -> str:
    """Return the 1-indexed character at position `pos` in the extended string."""
    L0 = len(seed)
    p = pos
    while p > L0:
        d = p - L0
        # Find n >= 1 such that n*(n-1)/2 < d <= n*(n+1)/2
        m = math.isqrt(2 * d)
        n = m if m * (m + 1) >= 2 * d else m + 1
        prev_tri = n * (n - 1) // 2
        k = d - prev_tri  # 1 <= k <= n
        p = 2 * n - k
    return seed[p - 1]


def solve(seed: str, start: int, length: int) -> str:
    return "".join(char_at(seed, start + i) for i in range(length))


def main() -> None:
    example = """Seed: abcde
Password start: 60
Password length: 8"""
    ex_seed, ex_start, ex_len = parse_input(example)

    ex1 = solve(ex_seed, ex_start, ex_len)
    assert ex1 == "dceacbed", f"Example Part 1 failed: {ex1}"
    print(f"Example Part 1: {ex1} (PASS)")

    ex2 = solve(ex_seed, ex_start + 100_000_000_000_000, ex_len)
    assert ex2 == "edebcaac", f"Example Part 2 failed: {ex2}"
    print(f"Example Part 2: {ex2} (PASS)")

    input_path = Path("inputs/day08/puzzle_input.txt")
    seed, start, length = parse_input(input_path.read_text())

    ans1 = solve(seed, start, length)
    print(f"Part 1: {ans1}")

    ans2 = solve(seed, start + 100_000_000_000_000, length)
    print(f"Part 2: {ans2}")


if __name__ == "__main__":
    main()
