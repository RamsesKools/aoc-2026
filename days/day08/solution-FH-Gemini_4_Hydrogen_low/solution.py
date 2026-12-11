import math
from pathlib import Path


def parse_input(text: str) -> tuple[str, int, int]:
    lines = [line.strip() for line in text.strip().splitlines() if line.strip()]
    seed = lines[0].split(": ")[1]
    start = int(lines[1].split(": ")[1])
    length = int(lines[2].split(": ")[1])
    return seed, start, length


def get_char(seed: str, k: int) -> str:
    """Return the 1-based k-th character of the extended string."""
    L0 = len(seed)
    while k > L0:
        # Find n >= 1 such that L0 + n*(n-1)//2 < k <= L0 + n*(n+1)//2
        rem = k - L0
        # n*(n+1) >= 2*rem -> n approx (-1 + sqrt(1 + 8*rem)) / 2
        n = (math.isqrt(1 + 8 * rem) - 1) // 2
        while n * (n + 1) // 2 < rem:
            n += 1
        s_prev = L0 + n * (n - 1) // 2
        k = 2 * n + s_prev - k
    return seed[k - 1]


def solve(seed: str, start: int, length: int) -> str:
    return "".join(get_char(seed, start + i) for i in range(length))


def main():
    # Test Part 1 example
    ex1 = solve("abcde", 60, 8)
    assert ex1 == "dceacbed", f"Expected dceacbed, got {ex1}"

    # Test Part 2 example
    ex2 = solve("abcde", 100000000000060, 8)
    assert ex2 == "edebcaac", f"Expected edebcaac, got {ex2}"

    input_path = Path("inputs/day08/puzzle_input.txt")
    seed, start, length = parse_input(input_path.read_text())
    ans1 = solve(seed, start, length)
    ans2 = solve(seed, start + 100000000000000, length)
    print(f"Part 1: {ans1}")
    print(f"Part 2: {ans2}")


if __name__ == "__main__":
    main()
