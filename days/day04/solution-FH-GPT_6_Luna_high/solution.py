from pathlib import Path


INPUT = Path(__file__).resolve().parents[3] / "inputs" / "day04" / "puzzle_input.txt"


def minimum_instructions(barcode: str) -> int:
    """Return the shortest repeating instruction list compatible with barcode."""
    for period in range(1, len(barcode) + 1):
        for index in range(period, len(barcode)):
            left, right = barcode[index - period], barcode[index]
            if left != "?" and right != "?" and left != right:
                break
        else:
            return period
    raise ValueError("A barcode must contain at least one character")


def main() -> None:
    # Part Two treats the entire document as one barcode; only newlines vanish.
    barcode = "".join(INPUT.read_text().splitlines())
    print(minimum_instructions(barcode))


if __name__ == "__main__":
    example = """rro??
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
    assert minimum_instructions("".join(example.splitlines())) == 16
    main()
