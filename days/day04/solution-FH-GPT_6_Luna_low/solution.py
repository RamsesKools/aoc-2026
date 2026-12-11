from pathlib import Path


def minimum_instructions(barcode: str) -> int:
    """Return the shortest repeating instruction list compatible with barcode."""
    length = len(barcode)
    for period in range(1, length + 1):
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
    raise AssertionError("the full barcode length must always work")


def total_instructions(lines: list[str]) -> int:
    return sum(minimum_instructions(line) for line in lines if line)


def main() -> None:
    puzzle_input = Path(__file__).parents[3] / "inputs/day04/puzzle_input.txt"
    barcode = "".join(puzzle_input.read_text().split())
    print(minimum_instructions(barcode))


if __name__ == "__main__":
    main()
