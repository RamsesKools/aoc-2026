"""Advent of Code 2026 day 4: Perilous Pier."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
INPUT = ROOT / "inputs" / "day04" / "puzzle_input.txt"

EXAMPLE = """\
rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???
"""


def min_instructions(code: str) -> int:
    """Smallest period p such that all known colors agree within each residue class mod p."""
    n = len(code)
    for p in range(1, n + 1):
        seen: list[str | None] = [None] * p
        ok = True
        for i, c in enumerate(code):
            if c == "?":
                continue
            r = i % p
            if seen[r] is None:
                seen[r] = c
            elif seen[r] != c:
                ok = False
                break
        if ok:
            return p
    return max(n, 1)


def parse(text: str) -> list[str]:
    return [line.strip() for line in text.splitlines() if line.strip()]


def part1(text: str) -> int:
    return sum(min_instructions(code) for code in parse(text))


EXAMPLE2 = """\
rro??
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


def part2(text: str) -> int:
    return min_instructions("".join(parse(text)))


def main() -> None:
    ex = parse(EXAMPLE)
    assert [min_instructions(c) for c in ex] == [3, 2, 5, 4, 1, 1], [min_instructions(c) for c in ex]
    assert part1(EXAMPLE) == 16
    text = Path(sys.argv[1]).read_text() if len(sys.argv) > 1 else INPUT.read_text()
    assert "".join(parse(EXAMPLE2)) == "rro???g?g?????r???????g???yy?v?o???vb?g???y??v?or????r?o????????r??v?r"
    assert part2(EXAMPLE2) == 16, part2(EXAMPLE2)
    print("Part 1:", part1(text))
    print("Part 2:", part2(text))


if __name__ == "__main__":
    main()
