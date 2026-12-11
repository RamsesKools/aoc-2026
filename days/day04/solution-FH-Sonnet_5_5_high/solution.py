import sys
from pathlib import Path


def min_period(s: str) -> int:
    n = len(s)
    for p in range(1, n + 1):
        ok = True
        for r in range(p):
            known = {c for c in s[r::p] if c != "?"}
            if len(known) > 1:
                ok = False
                break
        if ok:
            return p
    return max(n, 1)


def solve(text: str) -> int:
    return sum(min_period(l.strip()) for l in text.splitlines() if l.strip())


def solve2(text: str) -> int:
    return min_period("".join(text.split()))


EXAMPLE2 = "rro??\n?g\n?g???\n??r?????\n??g?\n??\nyy?v?o\n???v\nb?g??\n?y??v?or\n????r?o\n??\n?????\n?r??v?r\n"
EXAMPLE = "rgbrgbrgbr\n?rv\no??v???y\n??bg?v??\n??b?????\n???\n"

if __name__ == "__main__":
    assert [min_period(l) for l in EXAMPLE.split()] == [3, 2, 5, 4, 1, 1]
    assert solve(EXAMPLE) == 16
    assert solve2(EXAMPLE2) == 16
    path = Path(__file__).resolve().parents[3] / "inputs/day04/puzzle_input.txt"
    print("Part 1:", solve(path.read_text()))
    print("Part 2:", solve2(path.read_text()))
