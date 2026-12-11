from pathlib import Path


def shortest_instructions(barcode: str) -> int:
    """Find the shortest repeating instruction period compatible with the barcode."""
    n = len(barcode)
    for period in range(1, n + 1):
        residues = [None] * period
        for index, color in enumerate(barcode):
            if color == '?':
                continue
            residue = index % period
            existing = residues[residue]
            if existing is not None and existing != color:
                break
            residues[residue] = color
        else:
            return period
    raise AssertionError("barcode is never compatible")


def solve(lines: list[str]) -> int:
    return sum(shortest_instructions(line) for line in lines)


def solve_giant(lines: list[str]) -> int:
    return shortest_instructions("".join(lines))


if __name__ == "__main__":
    part1_example = ["rgbrgbrgbr", "?rv", "o??v???y", "??bg?v??", "??b?????", "???"]
    assert solve(part1_example) == 16

    part2_example = [
        "rro??", "?g", "?g???", "??r?????", "??g?", "??", "yy?v?o", "???v",
        "b?g??", "?y??v?or", "????r?o", "??", "?????", "?r??v?r",
    ]
    assert solve_giant(part2_example) == 16

    input_path = Path(__file__).resolve().parents[3] / "inputs/day04/puzzle_input.txt"
    lines = input_path.read_text().strip().splitlines()
    print(solve_giant(lines))
