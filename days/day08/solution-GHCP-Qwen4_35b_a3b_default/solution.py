"""Advent of Code 2026 Day 8: Word Pass."""

from math import isqrt
from pathlib import Path

INPUT = Path(__file__).resolve().parents[3] / "inputs" / "day08" / "puzzle_input.txt"


def password(seed: str, start: int, length: int) -> str:
    """Return the password from the seed per the step algorithm.

    Step N appends the N letters starting at the Nth letter of the previous
    string, in reverse order. The password is read from the extended string,
    with `start` being the 1-based position of its first letter.
    """
    s = list(seed)
    target = start + length - 1  # 1-based end position needed
    n = 1
    while len(s) < target:
        chunk = s[n - 1:2 * n - 1]
        s.extend(reversed(chunk))
        n += 1
    return "".join(s[start - 1:start - 1 + length])


def char_at(seed: str, i: int) -> str:
    """Return the letter at 0-based index i of the final extended string.

    The string is never built: every appended letter copies an earlier letter,
    so each position can be traced back to a letter of the seed.

    Step n (1-based) appends the reverse of s[n-1:2n-1], occupying indices
    [L0+(n-1)n/2, L0+n(n+1)/2) where L0 = len(seed). Appended letter at block
    offset j therefore copies index 2n-2-j of the previous string.
    """
    l0 = len(seed)
    while True:
        if i < l0:
            return seed[i]
        m = i - l0
        # Smallest n with L0 + n(n+1)/2 > i; estimate then correct.
        n = (1 + isqrt(8 * m + 1)) // 2
        while l0 + (n - 1) * n // 2 > i:
            n -= 1
        while l0 + n * (n + 1) // 2 <= i:
            n += 1
        j = i - (l0 + (n - 1) * n // 2)
        i = 2 * n - 2 - j


def password_far(seed: str, start: int, length: int) -> str:
    """Part Two: password at `start`, which may be far beyond a buildable string."""
    return "".join(char_at(seed, start - 1 + k) for k in range(length))


def parse(text: str) -> tuple[str, int, int]:
    seed = start = length = None
    for line in text.splitlines():
        if line.startswith("Seed:"):
            seed = line.split(":", 1)[1].strip()
        elif line.startswith("Password start:"):
            start = int(line.split(":", 1)[1].strip())
        elif line.startswith("Password length:"):
            length = int(line.split(":", 1)[1].strip())
    return seed, start, length


def test_examples() -> None:
    assert password("abcde", 60, 8) == "dceacbed"
    assert password_far("abcde", 100000000000060, 8) == "edebcaac"


if __name__ == "__main__":
    test_examples()
    seed, start, length = parse(INPUT.read_text())
    print(password(seed, start, length))
    print(password_far(seed, start + 100000000000000, length))