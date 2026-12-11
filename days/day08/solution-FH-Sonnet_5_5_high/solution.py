import re
from math import isqrt
from pathlib import Path

OFFSET = 100000000000000


def parse(text):
    seed = re.search(r"Seed: (\w+)", text).group(1)
    start = int(re.search(r"start: (\d+)", text).group(1))
    length = int(re.search(r"length: (\d+)", text).group(1))
    return seed, start, length


def password(seed, start, length):
    """Part 1: brute force."""
    s = seed
    n = 1
    while len(s) < start - 1 + length:
        chunk = s[n - 1 : n - 1 + n]
        assert len(chunk) == n, "string too short for step"
        s += chunk[::-1]
        n += 1
    return s[start - 1 : start - 1 + length]


def char_at(seed, p):
    """0-indexed character of the infinite extended string, by walking back
    through the step that produced position p."""
    m = len(seed)
    while p >= m:
        # smallest n with m + n(n+1)/2 > p
        n = max(1, (isqrt(8 * (p - m) + 1) - 1) // 2 - 2)
        while m + n * (n + 1) // 2 <= p:
            n += 1
        while n > 1 and m + (n - 1) * n // 2 > p:
            n -= 1
        prev_len = m + (n - 1) * n // 2
        j = p - prev_len
        p = 2 * n - 2 - j  # chunk starts at index n-1, reversed
    return seed[p]


def password2(seed, start, length):
    return "".join(char_at(seed, start - 1 + i) for i in range(length))


if __name__ == "__main__":
    assert password("abcde", 60, 8) == "dceacbed"
    assert password2("abcde", 60, 8) == "dceacbed"
    for st in range(1, 300):
        assert password("abcde", st, 5) == password2("abcde", st, 5)
    assert password2("abcde", OFFSET + 60, 8) == "edebcaac"
    root = Path(__file__).resolve().parents[3]
    seed, start, length = parse((root / "inputs/day08/puzzle_input.txt").read_text())
    print("Part 1:", password(seed, start, length))
    assert password2(seed, start, length) == password(seed, start, length)
    print("Part 2:", password2(seed, start + OFFSET, length))
