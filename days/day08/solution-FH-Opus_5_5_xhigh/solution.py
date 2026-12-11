"""Advent of Code 2026 day 8: Word Pass."""

from pathlib import Path

INPUT = Path(__file__).resolve().parents[3] / "inputs" / "day08" / "puzzle_input.txt"

EXAMPLE = """Seed: abcde
Password start: 60
Password length: 8
"""


def parse(text: str) -> tuple[str, int, int]:
    vals = {}
    for line in text.strip().splitlines():
        key, _, val = line.partition(":")
        vals[key.strip().lower()] = val.strip()
    return vals["seed"], int(vals["password start"]), int(vals["password length"])


def simulate(seed: str, start: int, length: int) -> str:
    """Build the string step by step until it contains the password (start is 1-based)."""
    s = list(seed)
    n = 0
    while len(s) < start - 1 + length:
        n += 1
        block = s[n - 1 : 2 * n - 1]
        assert len(block) == n
        s.extend(reversed(block))
    return "".join(s[start - 1 : start - 1 + length])


def char_at(seed: str, p: int) -> str:
    """Letter at 0-based position p, resolved without building the string."""
    L0 = len(seed)
    while p >= L0:
        # find step n whose appended block contains p: blocks start at L0 + (n-1)n/2
        lo, hi = 1, 1
        while L0 + hi * (hi + 1) // 2 <= p:
            hi *= 2
        while lo < hi:
            mid = (lo + hi) // 2
            if L0 + mid * (mid + 1) // 2 > p:
                hi = mid
            else:
                lo = mid + 1
        n = lo
        k = p - (L0 + (n - 1) * n // 2)  # offset in block
        p = (n - 1) + (n - 1 - k)
    return seed[p]


def lookup(seed: str, start: int, length: int) -> str:
    return "".join(char_at(seed, start - 1 + i) for i in range(length))


def part1(text: str) -> str:
    seed, start, length = parse(text)
    return simulate(seed, start, length)


OFFSET = 100000000000000


def part2(text: str) -> str:
    seed, start, length = parse(text)
    return lookup(seed, start + OFFSET, length)


if __name__ == "__main__":
    ex = parse(EXAMPLE)
    assert simulate(*ex) == "dceacbed", simulate(*ex)
    assert lookup(*ex) == "dceacbed"
    full = "abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeacc"
    assert simulate("abcde", 1, len(full)) == full
    assert lookup("abcde", 1, len(full)) == full
    text = INPUT.read_text()
    seed, start, length = parse(text)
    a = part1(text)
    assert a == lookup(seed, start, length)
    print("Part 1:", a)
    assert part2(EXAMPLE) == "edebcaac", part2(EXAMPLE)
    print("Part 2:", part2(text))
