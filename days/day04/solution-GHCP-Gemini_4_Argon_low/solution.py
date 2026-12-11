from pathlib import Path

EXAMPLE = """\
rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???
"""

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


def min_instructions(barcode: str) -> int:
    n = len(barcode)
    for k in range(1, n + 1):
        valid = True
        for r in range(k):
            seen = None
            for i in range(r, n, k):
                ch = barcode[i]
                if ch != "?":
                    if seen is None:
                        seen = ch
                    elif seen != ch:
                        valid = False
                        break
            if not valid:
                break
        if valid:
            return k
    return n


def solve_part1(text: str) -> int:
    return sum(min_instructions(line.strip()) for line in text.splitlines() if line.strip())


def solve_part2(text: str) -> int:
    combined = "".join(line.strip() for line in text.splitlines() if line.strip())
    return min_instructions(combined)


if __name__ == "__main__":
    assert solve_part1(EXAMPLE) == 16, f"Expected 16, got {solve_part1(EXAMPLE)}"
    assert solve_part2(EXAMPLE2) == 16, f"Expected 16, got {solve_part2(EXAMPLE2)}"

    input_path = Path("inputs/day04/puzzle_input.txt")
    puzzle_input = input_path.read_text(encoding="utf-8")
    ans1 = solve_part1(puzzle_input)
    print(f"Part 1: {ans1}")
    ans2 = solve_part2(puzzle_input)
    print(f"Part 2: {ans2}")
