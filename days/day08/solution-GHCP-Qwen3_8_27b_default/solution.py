"""Day 8: Word Pass (parts 1 and 2).

Algorithm: on step N (N=1,2,3,...) take the N letters starting at the Nth
letter (1-indexed) of the current string, reverse them, and append to the end.
Repeat until the string is long enough to hold the password, then read it out.

Part 1 uses a direct simulation (small). Part 2 pushes the start to ~1e14, so
the full string cannot be stored; instead we look up a single character at a
position recursively without materialising the string.
"""
import os
import re


# ---- direct simulation (good for small starts, used for part 1 / testing) ----

def build(seed: str, start: int, length: int) -> str:
    s = list(seed)
    n = 1
    target = start + length - 1  # 1-indexed last position we need
    while len(s) < target:
        chunk = s[n - 1 : n - 1 + n]          # N letters from the Nth letter
        s.extend(reversed(chunk))
        n += 1
    return "".join(s)


def solve_small(seed: str, start: int, length: int) -> str:
    s = build(seed, start, length)
    return s[start - 1 : start - 1 + length]


# ---- single-character lookup by position (good for huge starts) ----

def char_at(seed: str, p: int) -> str:
    """Return the character at 0-indexed position p in the fully extended string."""
    seed_len = len(seed)
    # Find the block N (1-indexed) that position p lives in: block N occupies
    # 0-indexed positions [seed_len + N*(N-1)/2, seed_len + N*(N+1)/2).
    if p < seed_len:
        return seed[p]
    t = p - seed_len  # 0-indexed position within the appended blocks
    N = _block_for_t(t)
    q = t - N * (N - 1) // 2          # offset within block N, 0..N-1
    # block N is the reverse of chunk_N, whose i-th char is the char of the
    # pre-step-N string at 0-indexed position N-1+i.  So block N[q] is that
    # string at position N-1 + (N-1-q) = 2N-2-q.
    r = 2 * N - 2 - q
    return char_at(seed, r)


def _block_for_t(t: int) -> int:
    """Smallest N >= 1 with N*(N+1)//2 > t (t is 0-indexed within blocks)."""
    lo, hi = 1, 2
    while hi * (hi + 1) // 2 <= t:
        hi *= 2
    while lo < hi:
        mid = (lo + hi) // 2
        if mid * (mid + 1) // 2 > t:
            hi = mid
        else:
            lo = mid + 1
    return lo


def solve_big(seed: str, start: int, length: int) -> str:
    out = []
    for i in range(length):
        out.append(char_at(seed, start - 1 + i))
    return "".join(out)


# ---- input handling ----

def parse_input(text: str):
    seed = re.search(r"Seed:\s*(\S+)", text).group(1)
    start = int(re.search(r"Password start:\s*(\d+)", text).group(1))
    length = int(re.search(r"Password length:\s*(\d+)", text).group(1))
    return seed, start, length


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    input_path = os.path.join(
        here, "..", "..", "..",
        "inputs", "day08", "puzzle_input.txt",
    )
    with open(input_path) as f:
        text = f.read()

    # Example checks from the puzzle.
    assert solve_small("abcde", 60, 8) == "dceacbed", "example part 1 mismatch"
    assert solve_big("abcde", 100000000000060, 8) == "edebcaac", \
        "example part 2 mismatch"
    # The fast lookup must agree with the direct build for a medium start.
    assert solve_big("abcde", 60, 8) == solve_small("abcde", 60, 8)

    seed, start, length = parse_input(text)
    print("seed", seed, "start", start, "length", length)
    print("part1", solve_small(seed, start, length))
    print("part2", solve_big(seed, start + 100000000000000, length))


if __name__ == "__main__":
    main()
