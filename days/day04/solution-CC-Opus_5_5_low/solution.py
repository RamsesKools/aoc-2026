import sys
from pathlib import Path


def min_period(s: str) -> int:
    for p in range(1, len(s) + 1):
        seen = {}
        if all(c == "?" or seen.setdefault(i % p, c) == c for i, c in enumerate(s)):
            return p
    return 1


def solve(text: str) -> int:
    return sum(min_period(l) for l in text.split())


EXAMPLE = "rgbrgbrgbr\n?rv\no??v???y\n??bg?v??\n??b?????\n???\n"
assert [min_period(l) for l in EXAMPLE.split()] == [3, 2, 5, 4, 1, 1]
assert solve(EXAMPLE) == 16

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parents[3] / "inputs/day04/puzzle_input.txt"
    print(solve(Path(path).read_text()))
