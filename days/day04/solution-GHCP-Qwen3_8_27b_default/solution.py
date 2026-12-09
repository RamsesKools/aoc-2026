"""Day 4: Perilous Pier.

Part One: each input line is one barcode; sum the fewest printer instructions
per barcode.
Part Two: the input is actually ONE barcode (newlines removed); report the fewest
instructions for that single giant barcode.

A printer given a length-p instruction sequence fills output position i with slot
(i mod p). A barcode B (with '?' = illegible) is reproducible with p instructions
iff every residue class modulo p contains at most one distinct known color
(wildcards take any color). The fewest instructions is the smallest such p.
"""

from pathlib import Path

COLORS = "rogybv"


def minimal_period(b: str) -> int:
    """Fewest instructions (smallest period p) to reproduce barcode b."""
    L = len(b)
    if L == 0:
        return 0

    # Bit i of a mask is set when position i is that color / is known.
    known = 0
    masks = {c: 0 for c in COLORS}
    for i, ch in enumerate(b):
        if ch == "?":
            continue
        known |= 1 << i
        if ch in masks:
            masks[ch] |= 1 << i

    # bad[d] = some known position i has B[i] != B[i+d].
    # A period p is invalid iff some bad distance d is a multiple of p
    # (then i and i+d share a residue class mod p but differ in color).
    bad = [False] * L
    for d in range(1, L):
        ksh = known >> d
        for c in COLORS:
            cm = masks[c]
            # positions where B[i]=c and i+d is known, but B[i+d] != c
            if (cm & ksh) & ~(cm >> d) & ((1 << (L - d)) - 1):
                bad[d] = True
                break

    # Smallest p that divides no bad distance (p = L is always valid).
    for p in range(1, L + 1):
        m = p
        while m <= L - 1:
            if bad[m]:
                break
            m += p
        else:
            return p
    return L


def part_one(lines: list[str]) -> int:
    return sum(minimal_period(line) for line in lines)


def part_two(text: str) -> int:
    # The document is one barcode with spurious newlines removed.
    giant = text.replace("\n", "").replace("\r", "")
    return minimal_period(giant)


def _load_text() -> str:
    for parent in [Path(__file__).resolve().parent, *Path(__file__).resolve().parents]:
        candidate = parent / "inputs" / "day04" / "puzzle_input.txt"
        if candidate.is_file():
            return candidate.read_text()
    raise FileNotFoundError("Could not locate inputs/day04/puzzle_input.txt")


def main() -> None:
    # Example tests from the puzzle files.
    example_part1 = ["rgbrgbrgbr", "?rv", "o??v???y", "??bg?v??", "??b?????", "???"]
    assert part_one(example_part1) == 16, part_one(example_part1)

    example_part2 = (
        "rro??\n?g\n?g???\n??r?????\n??g?\n??\nyy?v?o\n???v\nb?g??\n"
        "?y??v?or\n????r?o\n??\n?????\n?r??v?r"
    )
    assert part_two(example_part2) == 16, part_two(example_part2)

    text = _load_text()
    print("part one:", part_one(text.splitlines()))
    print("part two:", part_two(text))


if __name__ == "__main__":
    main()
