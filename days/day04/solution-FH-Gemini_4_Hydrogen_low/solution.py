from pathlib import Path


def min_instructions(barcode: str) -> int:
    n = len(barcode)
    for p in range(1, n + 1):
        valid = True
        for r in range(p):
            seen = None
            for i in range(r, n, p):
                ch = barcode[i]
                if ch != "?":
                    if seen is None:
                        seen = ch
                    elif seen != ch:
                        valid = False
                        break
            if not valid:
                break
        if valid:
            return p
    return n


def solve_part1(lines: list[str]) -> int:
    return sum(min_instructions(line.strip()) for line in lines if line.strip())


def solve_part2(lines: list[str]) -> int:
    giant_barcode = "".join(line.strip() for line in lines if line.strip())
    return min_instructions(giant_barcode)


def main() -> None:
    example1 = [
        "rgbrgbrgbr",
        "?rv",
        "o??v???y",
        "??bg?v??",
        "??b?????",
        "???",
    ]
    assert [min_instructions(b) for b in example1] == [3, 2, 5, 4, 1, 1]
    assert solve_part1(example1) == 16

    example2 = [
        "rro??",
        "?g",
        "?g???",
        "??r?????",
        "??g?",
        "??",
        "yy?v?o",
        "???v",
        "b?g??",
        "?y??v?or",
        "????r?o",
        "??",
        "?????",
        "?r??v?r",
    ]
    assert solve_part2(example2) == 16

    input_path = Path("inputs/day04/puzzle_input.txt")
    lines = input_path.read_text().splitlines()
    print("Part 1:", solve_part1(lines))
    print("Part 2:", solve_part2(lines))


if __name__ == "__main__":
    main()
