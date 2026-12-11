import re
from math import isqrt
from pathlib import Path


def extend(seed: str, needed: int) -> str:
    """Brute-force extension, only for small inputs and tests."""
    s = seed
    step = 1
    while len(s) < needed:
        s += s[step - 1 : 2 * step - 1][::-1]
        step += 1
    return s


def char_at(seed: str, pos: int) -> str:
    """Letter at 1-indexed position `pos` of the fully extended string.

    Step n appends the reversed block of letters at 1-indexed positions
    n..2n-1 of the string before it. So an appended position q (1-indexed)
    within block n came from position 2n-q, which is always earlier.
    Each lookup jumps back to roughly sqrt(2*pos), so this is fast.
    """
    L0 = len(seed)
    p = pos
    while p > L0:
        # Find smallest n with L0 + n(n+1)/2 >= p, i.e. the step that wrote p.
        n = max(1, (isqrt(8 * (p - L0) + 1) - 1) // 2)
        while L0 + n * (n + 1) // 2 < p:
            n += 1
        while n > 1 and L0 + (n - 1) * n // 2 >= p:
            n -= 1
        prev_len = L0 + (n - 1) * n // 2
        q = p - prev_len  # 1..n within the appended block
        p = 2 * n - q
    return seed[p - 1]


def password(seed: str, start: int, length: int) -> str:
    return "".join(char_at(seed, start + i) for i in range(length))


def parse(text: str) -> tuple[str, int, int]:
    seed = re.search(r"Seed:\s*(\S+)", text).group(1)
    start = int(re.search(r"Password start:\s*(\d+)", text).group(1))
    length = int(re.search(r"Password length:\s*(\d+)", text).group(1))
    return seed, start, length


def test() -> None:
    # Part One example
    assert password("abcde", 60, 8) == "dceacbed"
    # Part Two example
    assert password("abcde", 100000000000060, 8) == "edebcaac"
    # Fast lookup agrees with brute-force extension on a long prefix
    for seed in ("abcde", "bckpswvt"):
        s = extend(seed, 3000)
        for p in range(1, 3001):
            assert char_at(seed, p) == s[p - 1], (seed, p)


if __name__ == "__main__":
    test()
    path = Path(__file__).resolve().parents[3] / "inputs" / "day08" / "puzzle_input.txt"
    seed, start, length = parse(path.read_text())
    print("Part one:", password(seed, start, length))
    print("Part two:", password(seed, start + 100_000_000_000_000, length))
