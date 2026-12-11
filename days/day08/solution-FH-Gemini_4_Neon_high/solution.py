import math
from pathlib import Path

PART2_OFFSET = 100_000_000_000_000


def parse_input(text: str) -> tuple[str, int, int]:
    seed = ""
    start = 0
    length = 0
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        key, value = line.split(":", 1)
        key = key.strip().lower()
        value = value.strip()
        if key == "seed":
            seed = value
        elif key == "password start":
            start = int(value)
        elif key == "password length":
            length = int(value)
    return seed, start, length


def char_at(seed: str, pos: int) -> str:
    """Return the 1-indexed character at position `pos` in the extended string."""
    seed_len = len(seed)
    while pos > seed_len:
        d = pos - seed_len
        n = math.isqrt(2 * d)
        while n * (n + 1) // 2 < d:
            n += 1
        while (n - 1) * n // 2 >= d:
            n -= 1
        prev_tri = (n - 1) * n // 2
        k = d - prev_tri  # 1 <= k <= n
        pos = 2 * n - k
    return seed[pos - 1]


def get_password(seed: str, start: int, length: int) -> str:
    return "".join(char_at(seed, pos) for pos in range(start, start + length))


def solve_part1(text: str) -> str:
    seed, start, length = parse_input(text)
    return get_password(seed, start, length)


def solve_part2(text: str) -> str:
    seed, start, length = parse_input(text)
    return get_password(seed, start + PART2_OFFSET, length)


def test_examples() -> None:
    # Verify char_at against brute-force extension for the first 2000 characters
    seed = "abcde"
    s = seed
    n = 1
    while len(s) < 2000:
        s += s[n - 1 : 2 * n - 1][::-1]
        n += 1
    for pos in range(1, len(s) + 1):
        assert char_at(seed, pos) == s[pos - 1], f"Mismatch at pos {pos}"

    example_input = """Seed: abcde
Password start: 60
Password length: 8
"""
    p1 = solve_part1(example_input)
    assert p1 == "dceacbed", f"Part 1 example: expected dceacbed, got {p1}"

    p2 = solve_part2(example_input)
    assert p2 == "edebcaac", f"Part 2 example: expected edebcaac, got {p2}"


def main() -> None:
    test_examples()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day08" / "puzzle_input.txt"
    text = input_path.read_text()
    print("Part 1:", solve_part1(text))
    print("Part 2:", solve_part2(text))


if __name__ == "__main__":
    main()
