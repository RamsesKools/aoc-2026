"""Advent of Code 2026, day 4: Perilous Pier — Part One.

Each barcode is a string over 'rgb yv' + '?' (unknown, matches any color).
The printer repeats a fixed list of instructions (single colors) until the
barcode length is reached, then cuts off the excess. The fewest instructions
for a barcode is the smallest k such that some length-k instruction list
produces exactly the barcode.

A length-k instruction list works iff all known characters at positions
congruent modulo k agree. Equivalently, k is valid iff k does not divide the
distance between any two known positions holding different colors:
call such a distance "bad". The minimum cost is the smallest k <= n with no
bad distance divisible by k (k = n always works).
"""
from pathlib import Path

EXAMPLE = """rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???"""
EXAMPLE_EXPECTED = 16


def min_instructions(barcode: str) -> int:
    n = len(barcode)
    bad = set()
    for i, ci in enumerate(barcode):
        if ci == "?":
            continue
        for j in range(i + 1, n):
            cj = barcode[j]
            if cj != "?" and cj != ci:
                bad.add(j - i)
    for k in range(1, n + 1):
        if all(d % k for d in bad):
            return k
    return n  # unreachable: k = n always has no bad multiple


def total_instructions(text: str) -> int:
    return sum(min_instructions(line) for line in text.splitlines() if line.strip())


def main() -> None:
    assert total_instructions(EXAMPLE) == EXAMPLE_EXPECTED, "example check failed"
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day04" / "puzzle_input.txt"
    print("Part 1:", total_instructions(input_path.read_text()))



# --- Part Two ---

EXAMPLE2 = """rro??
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
?r??v?r"""
EXAMPLE2_EXPECTED = 16


def part2_total(text: str) -> int:
    # The document is one barcode; remove all newlines first.
    return min_instructions("".join(text.split()))


def main2() -> None:
    assert part2_total(EXAMPLE2) == EXAMPLE2_EXPECTED, "example2 check failed"
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day04" / "puzzle_input.txt"
    print("Part 2:", part2_total(input_path.read_text()))


if __name__ == "__main__":
    main()
    main2()
