"""Day 8: Word Pass."""

import sys
from math import isqrt
from pathlib import Path


def parse(text: str) -> tuple[str, int, int]:
    """Parse the seed, password start (1-indexed) and password length."""
    values: dict[str, str] = {}
    for line in text.splitlines():
        if ":" in line:
            key, _, value = line.partition(":")
            values[key.strip()] = value.strip()
    return values["Seed"], int(values["Password start"]), int(values["Password length"])


def extend(seed: str, needed: int) -> str:
    """Extend the seed until it has at least `needed` letters.

    On step N, copy the N letters starting at the Nth letter (1-indexed),
    reversed, to the end of the string.
    """
    s = seed
    step = 1
    while len(s) < needed:
        chunk = s[step - 1 : 2 * step - 1]
        s += chunk[::-1]
        step += 1
    return s


def password(seed: str, start: int, length: int) -> str:
    """Part 1: build the string directly; it is short enough."""
    needed = start + length - 1
    extended = extend(seed, needed)
    return extended[start - 1 : start - 1 + length]


def letter_at(seed: str, pos: int) -> str:
    """Letter at 1-indexed position `pos` of the fully extended string, without building it.

    Step N appends N letters at positions L + 1 .. L + N, where L = len(seed) + (N-1)N/2
    is the length before step N. The letter at position p = L + k (1 <= k <= N) is the
    reverse of the chunk at positions N .. 2N-1, so it equals the letter at 2N - k.
    Repeat until the position falls inside the seed.
    """
    base = len(seed)
    p = pos
    while p > base:
        # Smallest N with base + N(N+1)/2 >= p.
        n = max(1, isqrt(2 * (p - base)) - 1)
        while base + n * (n + 1) // 2 < p:
            n += 1
        k = p - (base + (n - 1) * n // 2)
        p = 2 * n - k
    return seed[p - 1]


def password_far(seed: str, start: int, length: int) -> str:
    """Part 2: letters at a huge offset, found one by one."""
    return "".join(letter_at(seed, start + i) for i in range(length))


def main() -> None:
    if len(sys.argv) > 1:
        path = Path(sys.argv[1])
    else:
        path = Path(__file__).resolve().parents[2].parent / "inputs" / "day08" / "puzzle_input.txt"
    seed, start, length = parse(path.read_text())
    print("Part 1:", password(seed, start, length))
    offset = 100_000_000_000_000
    print("Part 2:", password_far(seed, start + offset, length))


if __name__ == "__main__":
    main()
