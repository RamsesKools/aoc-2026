from pathlib import Path


def minimum_instructions(barcode: str) -> int:
    """Return the shortest periodic instruction sequence matching known colors."""
    for length in range(1, len(barcode) + 1):
        residues = [set() for _ in range(length)]

        possible = True
        for position, color in enumerate(barcode):
            if color == "?":
                continue
            residue = residues[position % length]
            residue.add(color)
            if len(residue) > 1:
                possible = False
                break

        if possible:
            return length

    raise AssertionError("Every barcode should be printable")


def solve(lines: list[str]) -> int:
    return sum(minimum_instructions(line) for line in lines if line)


def solve_giant(lines: list[str]) -> int:
    barcode = "".join(lines)
    return minimum_instructions(barcode)


def main() -> None:
    example = """rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???"""
    example_barcodes = example.splitlines()
    assert [minimum_instructions(barcode) for barcode in example_barcodes] == [3, 2, 5, 4, 1, 1]
    assert solve(example_barcodes) == 16

    giant_example = """rro??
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
    assert solve_giant(giant_example.splitlines()) == 16

    input_path = Path("inputs/day04/puzzle_input.txt")
    lines = input_path.read_text().splitlines()
    print("Part One:", solve(lines))
    print("Part Two:", solve_giant(lines))


if __name__ == "__main__":
    main()
