import sys
from pathlib import Path


def min_period(s: str) -> int:
    n = len(s)
    masks = {}
    for i, c in enumerate(s):
        if c != "?":
            masks[c] = masks.get(c, 0) | (1 << i)
    known = 0
    for m in masks.values():
        known |= m
    pairs = [(m, known & ~m) for m in masks.values()]
    bad = [False] * (n + 1)
    for d in range(1, n):
        # conflict: position i has colour c, position i+d known and not c (or reverse)
        bad[d] = any((m << d) & o or (o << d) & m for m, o in pairs)
    for p in range(1, n + 1):
        if not any(bad[p::p]):
            return p
    return n


EXAMPLE = """rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r
"""
assert min_period("".join(EXAMPLE.split())) == 16
for t, e in [("rgbrgbrgbr", 3), ("?rv", 2), ("o??v???y", 5), ("??bg?v??", 4), ("??b?????", 1), ("???", 1)]:
    assert min_period(t) == e

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parents[3] / "inputs/day04/puzzle_input.txt"
    print(min_period("".join(Path(path).read_text().split())))
