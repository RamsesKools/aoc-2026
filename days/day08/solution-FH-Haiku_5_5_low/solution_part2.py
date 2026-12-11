import re
import sys
from pathlib import Path


def char_at(seed: str, p: int) -> str:
    """Return the character at 0-indexed position p of the fully extended string."""
    n0 = len(seed)
    while p >= n0:
        # Find step N whose block contains p. Length after step N is n0 + N(N+1)/2.
        lo, hi = 1, 1
        while n0 + hi * (hi + 1) // 2 <= p:
            hi *= 2
        while lo < hi:
            mid = (lo + hi) // 2
            if n0 + mid * (mid + 1) // 2 > p:
                hi = mid
            else:
                lo = mid + 1
        n = lo
        block_start = n0 + (n - 1) * n // 2
        j = p - block_start
        # Block N is the reversed copy of positions [n-1, 2n-2].
        p = 2 * n - 2 - j
    return seed[p]


def password(seed: str, start: int, length: int) -> str:
    return "".join(char_at(seed, i) for i in range(start - 1, start - 1 + length))


def main() -> None:
    if len(sys.argv) > 1:
        text = Path(sys.argv[1]).read_text()
    else:
        text = Path(__file__).resolve().parents[3].joinpath("inputs/day08/puzzle_input.txt").read_text()
    seed = re.search(r"Seed:\s*(\S+)", text).group(1)
    start = int(re.search(r"Password start:\s*(\d+)", text).group(1))
    length = int(re.search(r"Password length:\s*(\d+)", text).group(1))
    print(password(seed, start + 100000000000000, length))


if __name__ == "__main__":
    main()
