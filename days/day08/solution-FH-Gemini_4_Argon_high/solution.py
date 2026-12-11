import math
from pathlib import Path


def parse_input(text: str) -> tuple[str, int, int]:
    lines = [line.strip() for line in text.strip().splitlines() if line.strip()]
    seed = lines[0].split(":", 1)[1].strip()
    start = int(lines[1].split(":", 1)[1].strip())
    length = int(lines[2].split(":", 1)[1].strip())
    return seed, start, length


def get_char_at(seed: str, pos: int) -> str:
    """Return the character at 1-indexed position `pos`."""
    l0 = len(seed)
    while pos > l0:
        offset = pos - l0
        # Find smallest N >= 1 such that N * (N + 1) // 2 >= offset
        # N^2 + N - 2*offset >= 0
        n = (math.isqrt(8 * offset - 7) + 1) // 2
        prev_total = l0 + (n - 1) * n // 2
        k = pos - prev_total  # 1 <= k <= n
        pos = 2 * n - k
    return seed[pos - 1]


def solve(seed: str, start: int, length: int) -> str:
    return "".join(get_char_at(seed, pos) for pos in range(start, start + length))


def test_examples() -> None:
    example = """
Seed: abcde
Password start: 60
Password length: 8
"""
    seed, start, length = parse_input(example)
    ans1 = solve(seed, start, length)
    assert ans1 == "dceacbed", f"Part 1 example failed: expected dceacbed, got {ans1}"

    ans2 = solve(seed, start + 100_000_000_000_000, length)
    assert ans2 == "edebcaac", f"Part 2 example failed: expected edebcaac, got {ans2}"


if __name__ == "__main__":
    test_examples()
    input_path = Path("inputs/day08/puzzle_input.txt")
    seed, start, length = parse_input(input_path.read_text())
    print("Part 1:", solve(seed, start, length))
    print("Part 2:", solve(seed, start + 100_000_000_000_000, length))
