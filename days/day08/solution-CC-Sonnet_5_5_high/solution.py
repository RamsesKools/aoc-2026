import re
from math import isqrt
from pathlib import Path

OFFSET = 100000000000000


def parse(text):
    seed = re.search(r"Seed:\s*(\w+)", text).group(1)
    start = int(re.search(r"Password start:\s*(\d+)", text).group(1))
    length = int(re.search(r"Password length:\s*(\d+)", text).group(1))
    return seed, start, length


def password_brute(seed, start, length):
    s = list(seed)
    need = start - 1 + length
    n = 1
    while len(s) < need:
        s.extend(s[n - 1 : n - 1 + n][::-1])
        n += 1
    return "".join(s[start - 1 : start - 1 + length])


def char_at(seed, p):
    """Character at 0-based position p of the infinitely extended string.

    Length after step n is L(n) = len(seed) + n(n+1)/2. Step n appends block
    [L(n-1), L(n)); its j-th letter is S[2n-2-j], an earlier position.
    """
    L0 = len(seed)
    while p >= L0:
        # smallest n with L(n) > p, i.e. n(n+1)/2 > p - L0
        d = p - L0
        n = (isqrt(8 * d + 1) - 1) // 2  # largest n with n(n+1)/2 <= d
        n += 1
        while L0 + n * (n + 1) // 2 <= p:
            n += 1
        while n > 1 and L0 + (n - 1) * n // 2 > p:
            n -= 1
        j = p - (L0 + (n - 1) * n // 2)
        p = 2 * n - 2 - j
    return seed[p]


def password(seed, start, length):
    return "".join(char_at(seed, start - 1 + i) for i in range(length))


def main():
    assert password_brute("abcde", 60, 8) == "dceacbed"
    assert password("abcde", 60, 8) == "dceacbed"
    assert password("abcde", OFFSET + 60, 8) == "edebcaac"
    for seed in ("abcde", "xy", "bckpswvt"):
        for start in range(1, 400, 7):
            assert password(seed, start, 12) == password_brute(seed, start, 12), (seed, start)
    path = Path(__file__).resolve().parents[3] / "inputs" / "day08" / "puzzle_input.txt"
    seed, start, length = parse(path.read_text())
    print("Part 1:", password(seed, start, length))
    print("Part 2:", password(seed, start + OFFSET, length))


if __name__ == "__main__":
    main()
