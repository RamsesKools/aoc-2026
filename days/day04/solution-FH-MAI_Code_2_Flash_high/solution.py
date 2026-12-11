from pathlib import Path


def minimum_instructions(barcode: str) -> int:
    """Find the shortest repeating instruction sequence compatible with a barcode."""
    for length in range(1, len(barcode) + 1):
        residue_colors = [None] * length
        compatible = True

        for index, color in enumerate(barcode):
            if color == "?":
                continue

            residue = index % length
            if residue_colors[residue] is None:
                residue_colors[residue] = color
            elif residue_colors[residue] != color:
                compatible = False
                break

        if compatible:
            return length

    raise AssertionError("The full barcode length should always be compatible")


def solve(document: str) -> int:
    barcode = "".join(document.splitlines())
    return minimum_instructions(barcode)


def main() -> None:
    puzzle_input = Path(__file__).resolve().parents[3] / "inputs/day04/puzzle_input.txt"
    document = puzzle_input.read_text().strip()
    print(solve(document))


if __name__ == "__main__":
    main()
