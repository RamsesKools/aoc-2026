from math import isqrt
from pathlib import Path
import re
import sys

OFFSET = 100_000_000_000_000


def char_at(seed: str, p: int) -> str:
    """Return the character at 0-indexed position p of the fully extended string,
    without building it. Each appended character at position p is a copy of an
    earlier position, so trace it back until it lands inside the seed."""
    n = len(seed)
    while p >= n:
        # Smallest step N with n + N*(N+1)/2 > p: the step that wrote position p.
        need = p - n
        N = isqrt(2 * need)
        while n + N * (N + 1) // 2 <= p:
            N += 1
        while N > 1 and n + (N - 1) * N // 2 > p:
            N -= 1
        prev_len = n + (N - 1) * N // 2
        k = p - prev_len  # offset within the block appended by step N
        p = 2 * N - 2 - k  # the block copies positions 2N-2 down to N-1
    return seed[p]


def password(seed: str, start: int, length: int) -> str:
    return "".join(char_at(seed, start - 1 + i) for i in range(length))


def parse(text: str) -> tuple[str, int, int]:
    seed = re.search(r"Seed:\s*(\S+)", text).group(1)
    start = int(re.search(r"Password start:\s*(\d+)", text).group(1))
    length = int(re.search(r"Password length:\s*(\d+)", text).group(1))
    return seed, start, length


def brute(seed: str, total: int) -> str:
    s = seed
    n = 1
    while len(s) < total:
        s += s[n - 1 : 2 * n - 1][::-1]
        n += 1
    return s


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        # Check against brute force for many positions, and the part 2 example.
        for seed in ["abcde", "bckpswvt"]:
            full = brute(seed, 3000)
            for p in range(len(full)):
                assert char_at(seed, p) == full[p], (seed, p)
        assert password("abcde", 60, 8) == "dceacbed"
        assert password("abcde", 100_000_000_000_000 + 60, 8) == "edebcaac"
        print("self-test ok")
        sys.exit(0)
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("inputs/day08/puzzle_input.txt")
    seed, start, length = parse(path.read_text())
    print(password(seed, start + OFFSET, length))
