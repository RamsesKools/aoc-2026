import math
from pathlib import Path


def parse_input(text: str) -> tuple[str, int, int]:
    seed = ""
    start = 0
    length = 0
    for line in text.strip().splitlines():
        line = line.strip()
        if line.startswith("Seed:"):
            seed = line.split(":", 1)[1].strip()
        elif line.startswith("Password start:"):
            start = int(line.split(":", 1)[1].strip())
        elif line.startswith("Password length:"):
            length = int(line.split(":", 1)[1].strip())
    return seed, start, length


def get_char(seed: str, pos: int) -> str:
    """Return the 1-indexed character at position `pos` in the infinite extended string."""
    s_len = len(seed)
    while pos > s_len:
        # Find step N that produced position `pos`.
        # Step N starts after length s_len + N*(N-1)//2 and ends at s_len + N*(N+1)//2.
        # So we need the smallest integer N >= 1 such that N*(N+1) >= 2*(pos - s_len).
        rem = pos - s_len
        n = (math.isqrt(8 * rem - 7) + 1) // 2
        prev_len = s_len + n * (n - 1) // 2
        offset = pos - prev_len  # 1 <= offset <= n
        # Step n copies s[n .. 2n-1] (1-indexed) in reverse order:
        # offset 1 comes from 2n - 1, offset k comes from 2n - k.
        pos = 2 * n - offset
    return seed[pos - 1]


def solve(seed: str, start: int, length: int) -> str:
    return "".join(get_char(seed, start + i) for i in range(length))


def part1(text: str) -> str:
    seed, start, length = parse_input(text)
    return solve(seed, start, length)


def part2(text: str) -> str:
    seed, start, length = parse_input(text)
    return solve(seed, start + 100_000_000_000_000, length)


if __name__ == "__main__":
    example = """Seed: abcde
Password start: 60
Password length: 8"""
    assert part1(example) == "dceacbed", f"Part 1 example failed: {part1(example)}"
    assert part2(example) == "edebcaac", f"Part 2 example failed: {part2(example)}"

    input_path = Path("inputs/day08/puzzle_input.txt")
    text = input_path.read_text()
    print("Part 1:", part1(text))
    print("Part 2:", part2(text))
