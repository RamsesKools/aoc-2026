from pathlib import Path


def minimum_instructions(barcode: str) -> int:
    length = len(barcode)
    for period in range(1, length + 1):
        residue_colors: dict[int, set[str]] = {}
        valid = True
        for index, color in enumerate(barcode):
            if color == "?":
                continue
            residue = index % period
            colors = residue_colors.setdefault(residue, set())
            colors.add(color)
            if len(colors) > 1:
                valid = False
                break
        if valid:
            return period
    return length


def solve_part_one(lines: list[str]) -> int:
    return sum(minimum_instructions(line) for line in lines)


def solve_part_two(lines: list[str]) -> int:
    barcode = "".join(line.strip() for line in lines if line.strip())
    return minimum_instructions(barcode)


if __name__ == "__main__":
    part_one_example = ["rgbrgbrgbr", "?rv", "o??v???y", "??bg?v??", "??b?????", "???"]
    assert solve_part_one(part_one_example) == 16

    part_two_example = [
        "rro??", "?g", "?g???", "??r?????", "??g?", "??", "yy?v?o",
        "???v", "b?g??", "?y??v?or", "????r?o", "??", "?????", "?r??v?r",
    ]
    assert solve_part_two(part_two_example) == 16

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day04" / "puzzle_input.txt"
    puzzle_input = input_path.read_text().splitlines()
    print(solve_part_two(puzzle_input))
