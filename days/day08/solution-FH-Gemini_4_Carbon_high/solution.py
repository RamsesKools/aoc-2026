import math
from pathlib import Path

PART2_OFFSET = 100_000_000_000_000


def parse_input(text: str) -> tuple[str, int, int]:
    lines = [line.strip() for line in text.strip().splitlines() if line.strip()]
    seed = ""
    start = 0
    length = 0
    for line in lines:
        key, val = [part.strip() for part in line.split(":", 1)]
        if key == "Seed":
            seed = val
        elif key == "Password start":
            start = int(val)
        elif key == "Password length":
            length = int(val)
    return seed, start, length


def solve_bruteforce(seed: str, start: int, length: int) -> str:
    s = seed
    target_len = start - 1 + length
    step = 1
    while len(s) < target_len:
        chunk = s[step - 1 : 2 * step - 1]
        assert len(chunk) == step, f"Expected chunk of len {step}, got {len(chunk)}"
        s += chunk[::-1]
        step += 1
    return s[start - 1 : start - 1 + length]


def char_at_1based(seed: str, pos: int) -> str:
    """Exact O(log log pos) lookup for 1-based position `pos`."""
    seed_len = len(seed)
    while pos > seed_len:
        # Find step n >= 1 such that seed_len + (n-1)*n//2 < pos <= seed_len + n*(n+1)//2
        k = pos - seed_len
        n = (math.isqrt(8 * k - 7) + 1) // 2
        prev_len = seed_len + (n - 1) * n // 2
        assert prev_len < pos <= prev_len + n
        j = pos - (prev_len + 1)  # 0-based index within step n's reversed chunk
        pos = 2 * n - 1 - j
    assert 1 <= pos <= seed_len
    return seed[pos - 1]


def solve(seed: str, start: int, length: int) -> str:
    return "".join(char_at_1based(seed, i) for i in range(start, start + length))


def run_tests() -> None:
    example = """
    Seed: abcde
    Password start: 60
    Password length: 8
    """
    seed, start, length = parse_input(example)
    assert (seed, start, length) == ("abcde", 60, 8)
    assert solve_bruteforce(seed, start, length) == "dceacbed"
    assert solve(seed, start, length) == "dceacbed"

    # Part 2 example
    p2_example = solve(seed, start + PART2_OFFSET, length)
    assert p2_example == "edebcaac", f"Expected edebcaac, got {p2_example}"

    # Verify against brute-force up to several thousand characters on puzzle seed shape
    test_seed = "abcdefgh"
    bf = solve_bruteforce(test_seed, 1, 5000)
    fast = solve(test_seed, 1, 5000)
    assert bf == fast


def main() -> None:
    run_tests()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day08" / "puzzle_input.txt"
    seed, start, length = parse_input(input_path.read_text())

    p1 = solve(seed, start, length)
    assert p1 == solve_bruteforce(seed, start, length)

    p2 = solve(seed, start + PART2_OFFSET, length)

    print(f"Part 1: {p1}")
    print(f"Part 2: {p2}")


if __name__ == "__main__":
    main()
