from pathlib import Path


def minimum_instructions(barcode: str) -> int:
    for length in range(1, len(barcode) + 1):
        colors = [None] * length
        for index, color in enumerate(barcode):
            if color == "?":
                continue
            slot = index % length
            if colors[slot] is not None and colors[slot] != color:
                break
            colors[slot] = color
        else:
            return length
    raise ValueError(f"No instruction sequence can reproduce {barcode!r}")


def main() -> None:
    input_path = Path(__file__).resolve().parents[3] / "inputs/day04/puzzle_input.txt"
    barcode = "".join(input_path.read_text().split())
    print(minimum_instructions(barcode))


if __name__ == "__main__":
    main()
