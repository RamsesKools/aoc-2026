from pathlib import Path
import sys


def minimum_instructions(barcode: str) -> int:
    """Return the shortest repeat length compatible with a damaged barcode."""
    for period in range(1, len(barcode) + 1):
        colors = [None] * period
        for index, color in enumerate(barcode):
            if color == "?":
                continue
            slot = index % period
            if colors[slot] is not None and colors[slot] != color:
                break
            colors[slot] = color
        else:
            return period
    raise ValueError("A non-empty barcode always has its full length as a period")


def total_instructions(barcodes: list[str]) -> int:
    return sum(minimum_instructions(barcode) for barcode in barcodes)


def minimum_giant_instructions(barcode: str) -> int:
    """Return the shortest repeat length compatible with a long barcode."""
    length = len(barcode)
    known = [(index, ord(color)) for index, color in enumerate(barcode) if color != "?"]

    for period in range(1, length + 1):
        if period * 2 > length:
            # Each residue occurs at most twice, so only positions one period
            # apart can conflict.
            for index, color in known:
                if index >= period:
                    previous = ord(barcode[index - period])
                    if previous != ord("?") and previous != color:
                        break
            else:
                return period
        else:
            # Track the readable color assigned to each instruction slot.
            slots = bytearray(period)
            for index, color in known:
                slot = index % period
                previous = slots[slot]
                if previous and previous != color:
                    break
                slots[slot] = color
            else:
                return period

    raise ValueError("A non-empty barcode always has its full length as a period")


def main() -> None:
    examples = ["rgbrgbrgbr", "?rv", "o??v???y", "??bg?v??", "??b?????", "???"]
    example_costs = [minimum_instructions(barcode) for barcode in examples]
    assert example_costs == [3, 2, 5, 4, 1, 1], example_costs
    assert sum(example_costs) == 16

    part_two_example = "".join(
        """rro??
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
?r??v?r""".splitlines()
    )
    assert minimum_giant_instructions(part_two_example) == 16

    input_path = (
        Path(sys.argv[1])
        if len(sys.argv) > 1
        else Path(__file__).resolve().parents[3] / "inputs/day04/puzzle_input.txt"
    )
    barcodes = input_path.read_text().splitlines()
    if not barcodes or any(not barcode for barcode in barcodes):
        raise ValueError("Expected one non-empty barcode per input line")
    print(minimum_giant_instructions("".join(barcodes)))


if __name__ == "__main__":
    main()
