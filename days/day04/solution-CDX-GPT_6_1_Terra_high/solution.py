from pathlib import Path


def minimum_instructions(barcode: str) -> int:
    for length in range(1, len(barcode) + 1):
        colors = [None] * length
        for index, color in enumerate(barcode):
            if color == "?":
                continue
            position = index % length
            if colors[position] is not None and colors[position] != color:
                break
            colors[position] = color
        else:
            return length
    raise ValueError("A barcode must not be empty")


def main() -> None:
    input_path = Path(__file__).resolve().parents[3] / "inputs/day04/puzzle_input.txt"
    barcodes = input_path.read_text().splitlines()
    print("Part 1:", sum(minimum_instructions(barcode) for barcode in barcodes))
    print("Part 2:", minimum_instructions("".join(barcodes)))


if __name__ == "__main__":
    main()
