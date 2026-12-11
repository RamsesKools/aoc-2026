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
    return sum(min_instructions(line) for line in lines if line)


def solve_part2(lines: list[str]) -> int:
    giant = "".join(lines)
    return min_instructions(giant)


def test_part1() -> None:
    example = [
        ("rgbrgbrgbr", 3),
        ("?rv", 2),
        ("o??v???y", 5),
        ("??bg?v??", 4),
        ("??b?????", 1),
        ("???", 1),
    ]
    for barcode, expected in example:
        got = min_instructions(barcode)
        assert got == expected, f"{barcode}: expected {expected}, got {got}"
    assert solve_part1([b for b, _ in example]) == 16


def test_part2() -> None:
    example_lines = [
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
    got = solve_part2(example_lines)
    assert got == 16, f"Part 2 example: expected 16, got {got}"


def main() -> None:
    test_part1()
    test_part2()
    input_path = Path("inputs/day04/puzzle_input.txt")
    lines = [line.strip() for line in input_path.read_text().splitlines() if line.strip()]
    print("Part 1:", solve_part1(lines))
    print("Part 2:", solve_part2(lines))


if __name__ == "__main__":
    main()
