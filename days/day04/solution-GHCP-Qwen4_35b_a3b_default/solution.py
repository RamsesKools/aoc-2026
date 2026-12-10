"""Advent of Code 2026 day 4: Perilous Pier.

For each barcode (a string over r/o/y/g/b/v and '?' for illegible positions),
find the shortest instruction sequence that, when repeated and truncated to
the barcode length, matches every known color. An instruction length k works
iff, for every residue class mod k, all known colors in that class agree.
The smallest such k is the answer for that barcode.
"""

import random
from pathlib import Path

EXAMPLE = """\
rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???
"""

EXAMPLE_ANSWER = 16

EXAMPLE_PART2_DOC = """\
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

EXAMPLE_PART2_BARCODE = (
    "rro???g?g?????r???????g???yy?v?o???vb?g???y??v?or????r?o????????r??v?r"
)
EXAMPLE_PART2_ANSWER = 16


def min_instructions(barcode: str) -> int:
    n = len(barcode)
    for k in range(1, n + 1):
        canon: dict[int, str] = {}
        ok = True
        for i, c in enumerate(barcode):
            if c == "?":
                continue
            r = i % k
            if r in canon:
                if canon[r] != c:
                    ok = False
                    break
            else:
                canon[r] = c
        if ok:
            return k
    raise ValueError(f"no instruction length found for {barcode!r}")


def total_instructions(text: str) -> int:
    return sum(min_instructions(line) for line in text.splitlines() if line)


def min_instructions_giant(barcode: str) -> int:
    """Same problem as min_instructions but for a long barcode, using bitsets.

    k is infeasible iff two known, differing colors sit at positions
    congruent mod k, i.e. at some distance d that is a multiple of k.
    So the answer is the smallest k for which no multiple d < n is a
    'conflict distance'. Conflict distances are computed with bitsets:
    a distance d conflicts iff (known & known >> d) has a bit not covered
    by the same-color masks, i.e. both positions known but with different
    colors.
    """
    n = len(barcode)
    masks: dict[str, int] = {}
    known = 0
    for i, c in enumerate(barcode):
        if c != "?":
            masks[c] = masks.get(c, 0) | (1 << i)
            known |= 1 << i
    conflict = [False] * n  # conflict[d] for d in 1..n-1
    for d in range(1, n):
        both = known & (known >> d)
        if both:
            same = 0
            for m in masks.values():
                same |= m & (m >> d)
            if both & ~same:
                conflict[d] = True
    for k in range(1, n + 1):
        if not any(conflict[d] for d in range(k, n, k)):
            return k
    raise ValueError(f"no instruction length found for barcode of length {n}")


def run_tests() -> None:
    assert min_instructions("rgbrgbrgbr") == 3
    assert min_instructions("?rv") == 2
    assert min_instructions("o??v???y") == 5
    assert min_instructions("??bg?v??") == 4
    assert min_instructions("??b?????") == 1
    assert min_instructions("???") == 1
    assert total_instructions(EXAMPLE) == EXAMPLE_ANSWER

    doc = "".join(EXAMPLE_PART2_DOC.splitlines())
    assert doc == EXAMPLE_PART2_BARCODE
    assert min_instructions_giant(EXAMPLE_PART2_BARCODE) == EXAMPLE_PART2_ANSWER
    # giant solver must agree with the simple solver on the example barcodes
    for line in EXAMPLE.splitlines():
        assert min_instructions_giant(line) == min_instructions(line)

    # randomized cross-check of the two solvers
    rng = random.Random(42)
    alphabet = "roygbv"
    for _ in range(500):
        n = rng.randint(1, 40)
        barcode = "".join(
            rng.choice(alphabet) if rng.random() < 0.5 else "?" for _ in range(n)
        )
        assert min_instructions_giant(barcode) == min_instructions(barcode), barcode

    print("all example tests passed")


def main() -> None:
    run_tests()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day04" / "puzzle_input.txt"
    text = input_path.read_text()
    print("part 1 answer:", total_instructions(text))
    barcode = "".join(text.splitlines())
    print("giant barcode length:", len(barcode))
    print("part 2 answer:", min_instructions_giant(barcode))


if __name__ == "__main__":
    main()