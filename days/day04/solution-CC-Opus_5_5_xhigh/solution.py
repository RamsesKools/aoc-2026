"""Advent of Code 2026 day 4: Perilous Pier."""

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


def fits(barcode: str, period: int) -> bool:
    """True if every residue class mod `period` has at most one known color."""
    for start in range(period):
        known = {c for c in barcode[start::period] if c != "?"}
        if len(known) > 1:
            return False
    return True


def min_instructions(barcode: str) -> int:
    for period in range(1, len(barcode) + 1):
        if fits(barcode, period):
            return period
    return max(1, len(barcode))


def part1(text: str) -> int:
    return sum(min_instructions(line) for line in text.split())


def bad_differences(barcode: str) -> list[bool]:
    """bad[d] is True if two known, different colors sit exactly d apart."""
    n = len(barcode)
    masks: dict[str, int] = {}
    for i, c in enumerate(barcode):
        if c != "?":
            masks[c] = masks.get(c, 0) | (1 << i)
    known = 0
    for m in masks.values():
        known |= m
    others = {c: known ^ m for c, m in masks.items()}
    bad = [False] * max(n, 1)
    for d in range(1, n):
        for c, m in masks.items():
            if (m << d) & others[c]:
                bad[d] = True
                break
    return bad


def min_instructions_fast(barcode: str) -> int:
    """Smallest period p such that no conflicting pair is a multiple of p apart."""
    n = len(barcode)
    bad = bad_differences(barcode)
    for period in range(1, n + 1):
        if not any(bad[d] for d in range(period, n, period)):
            return period
    return max(1, n)


def part2(text: str) -> int:
    return min_instructions_fast("".join(text.split()))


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


def test() -> None:
    expected = [3, 2, 5, 4, 1, 1]
    got = [min_instructions(line) for line in EXAMPLE.split()]
    assert got == expected, got
    assert part1(EXAMPLE) == 16
    assert all(
        min_instructions_fast(line) == min_instructions(line)
        for line in EXAMPLE.split()
    )
    joined = "".join(EXAMPLE2.split())
    assert joined == (
        "rro???g?g?????r???????g???yy?v?o???vb?g???y??v?or????r?o????????r??v?r"
    )
    assert min_instructions(joined) == 16
    assert part2(EXAMPLE2) == 16


if __name__ == "__main__":
    test()
    text = INPUT.read_text()
    print("Part 1:", part1(text))
    print("Part 2:", part2(text))
