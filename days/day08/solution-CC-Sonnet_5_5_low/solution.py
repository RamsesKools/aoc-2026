from math import isqrt
from pathlib import Path


def password(seed: str, start: int, length: int) -> str:
    """Extend the seed until it covers the password (start is 1-indexed)."""
    s = list(seed)
    end = start - 1 + length
    n = 0
    while len(s) < end:
        n += 1
        s.extend(s[n - 1 : 2 * n - 1][::-1])
    return "".join(s[start - 1 : end])


def letter(seed: str, i: int) -> str:
    """Letter at 0-indexed position i, found by tracing copies back to the seed."""
    size = len(seed)
    while i >= size:
        # Step n appends positions [size + n(n-1)/2, size + n(n+1)/2).
        n = (isqrt(8 * (i - size) + 1) + 1) // 2
        k = i - size - n * (n - 1) // 2
        # It copies positions n-1 .. 2n-2 in reverse.
        i = 2 * n - 2 - k
    return seed[i]


def far_password(seed: str, start: int, length: int) -> str:
    return "".join(letter(seed, i) for i in range(start - 1, start - 1 + length))


def parse(text: str) -> tuple[str, int, int]:
    values = [line.split(":")[1].strip() for line in text.strip().splitlines()]
    return values[0], int(values[1]), int(values[2])


if __name__ == "__main__":
    assert password("abcde", 60, 8) == "dceacbed"
    path = Path(__file__).parents[3] / "inputs/day08/puzzle_input.txt"
    seed, start, length = parse(path.read_text())
    print("Part 1:", password(seed, start, length))
    offset = 100_000_000_000_000
    assert far_password("abcde", offset + 60, 8) == "edebcaac"
    for test_seed in ("abcde", seed):
        assert far_password(test_seed, 1, 100_000) == password(test_seed, 1, 100_000)
    print("Part 2:", far_password(seed, start + offset, length))
