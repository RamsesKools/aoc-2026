from pathlib import Path


EXAMPLE_1 = """\
rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???
"""

EXAMPLE_2 = """\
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
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return sum(min_instructions(line) for line in lines)


def solve_part2(text: str) -> int:
    combined = "".join(line.strip() for line in text.splitlines() if line.strip())
    return min_instructions(combined)


if __name__ == "__main__":
    ex1_ans = solve_part1(EXAMPLE_1)
    assert ex1_ans == 16, f"Expected 16 for Example 1, got {ex1_ans}"

    ex2_ans = solve_part2(EXAMPLE_2)
    assert ex2_ans == 16, f"Expected 16 for Example 2, got {ex2_ans}"

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day04" / "puzzle_input.txt"
    text = input_path.read_text()
    print("Part 1:", solve_part1(text))
    print("Part 2:", solve_part2(text))
