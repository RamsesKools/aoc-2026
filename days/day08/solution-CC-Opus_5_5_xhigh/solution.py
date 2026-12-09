"""Advent of Code 2026 day 8: Word Pass."""

import re
from math import isqrt
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
INPUT = ROOT / "inputs" / "day08" / "puzzle_input.txt"

PART2_OFFSET = 100000000000000

EXAMPLE = """\
Seed: abcde
Password start: 60
Password length: 8
"""


def parse(text: str) -> tuple[str, int, int]:
    seed = re.search(r"Seed:\s*(\S+)", text).group(1)
    start = int(re.search(r"Password start:\s*(\d+)", text).group(1))
    length = int(re.search(r"Password length:\s*(\d+)", text).group(1))
    return seed, start, length


def extend(seed: str, needed: int) -> str:
    s = list(seed)
    n = 0
    while len(s) < needed:
        n += 1
        chunk = s[n - 1 : 2 * n - 1]
        assert len(chunk) == n
        s.extend(reversed(chunk))
    return "".join(s)


def letter_at(seed: str, p: int) -> str:
    """Letter at 0-based position p of the fully extended string."""
    base = len(seed)
    while p >= base:
        # Step n appends block [base + (n-1)n/2, base + n(n+1)/2).
        m = p - base
        n = (isqrt(8 * m + 1) + 1) // 2
        while (n - 1) * n // 2 > m:
            n -= 1
        while n * (n + 1) // 2 <= m:
            n += 1
        j = m - (n - 1) * n // 2
        # Block n is s[n-1 .. 2n-2] reversed, so offset j comes from 2n-2-j.
        p = 2 * n - 2 - j
    return seed[p]


def password(text: str, offset: int = 0) -> str:
    seed, start, length = parse(text)
    start += offset
    return "".join(letter_at(seed, start - 1 + i) for i in range(length))


def part2(text: str) -> str:
    return password(text, PART2_OFFSET)


def part1(text: str) -> str:
    seed, start, length = parse(text)
    s = extend(seed, start + length - 1)
    return s[start - 1 : start - 1 + length]


def main() -> None:
    # Example checks
    assert extend("abcde", 71) == (
        "abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeacc"
    ), extend("abcde", 71)
    assert part1(EXAMPLE) == "dceacbed", part1(EXAMPLE)
    for seed in ("abcde", "bckpswvt", "ab"):
        brute = extend(seed, 5000)
        assert all(letter_at(seed, p) == c for p, c in enumerate(brute)), seed
    assert password(EXAMPLE) == "dceacbed"
    assert part2(EXAMPLE) == "edebcaac", part2(EXAMPLE)

    text = Path(sys.argv[1]).read_text() if len(sys.argv) > 1 else INPUT.read_text()
    print("Part 1:", part1(text))
    print("Part 2:", part2(text))


if __name__ == "__main__":
    main()
