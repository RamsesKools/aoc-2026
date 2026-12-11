from pathlib import Path


EXAMPLE_PART1 = """\
rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???
"""

EXAMPLE_PART2 = """\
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
    known = [(i, ch) for i, ch in enumerate(barcode) if ch != "?"]
    for k in range(1, n + 1):
        residues: dict[int, str] = {}
        ok = True
        for i, ch in known:
            r = i % k
            prev = residues.get(r)
            if prev is None:
                residues[r] = ch
            elif prev != ch:
                ok = False
                break
        if ok:
            return k
    return n


def solve_part1(text: str) -> int:
    return sum(min_instructions(line) for line in text.splitlines() if line)


def solve_part2(text: str) -> int:
    giant_barcode = "".join(text.split())
    return min_instructions(giant_barcode)


def run_tests() -> None:
    expected_per_line = [3, 2, 5, 4, 1, 1]
    lines = [line for line in EXAMPLE_PART1.splitlines() if line]
    actual_per_line = [min_instructions(line) for line in lines]
    assert actual_per_line == expected_per_line, f"{actual_per_line} != {expected_per_line}"
    assert solve_part1(EXAMPLE_PART1) == 16
    assert solve_part2(EXAMPLE_PART2) == 16


def main() -> None:
    run_tests()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day04" / "puzzle_input.txt"
    puzzle_text = input_path.read_text(encoding="utf-8")
    print(f"Part 1: {solve_part1(puzzle_text)}")
    print(f"Part 2: {solve_part2(puzzle_text)}")


if __name__ == "__main__":
    main()
