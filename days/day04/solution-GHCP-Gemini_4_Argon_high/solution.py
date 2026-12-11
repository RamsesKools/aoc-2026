from pathlib import Path


EXAMPLE_INPUT_PART1 = """\
rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???
"""

EXAMPLE_INPUT_PART2 = """\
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
        for rem in range(k):
            seen = None
            for i in range(rem, n, k):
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
    giant_barcode = "".join(line.strip() for line in text.splitlines() if line.strip())
    return min_instructions(giant_barcode)


def main() -> None:
    assert solve_part1(EXAMPLE_INPUT_PART1) == 16
    assert solve_part2(EXAMPLE_INPUT_PART2) == 16

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day04" / "puzzle_input.txt"
    puzzle_text = input_path.read_text(encoding="utf-8")
    part1_ans = solve_part1(puzzle_text)
    part2_ans = solve_part2(puzzle_text)
    print(f"Part 1: {part1_ans}")
    print(f"Part 2: {part2_ans}")


if __name__ == "__main__":
    main()
