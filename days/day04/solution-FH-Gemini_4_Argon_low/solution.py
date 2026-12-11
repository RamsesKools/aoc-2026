from pathlib import Path


def min_instructions(barcode: str) -> int:
    n = len(barcode)
    for k in range(1, n + 1):
        possible = True
        for r in range(k):
            seen = None
            for i in range(r, n, k):
                c = barcode[i]
                if c != "?":
                    if seen is None:
                        seen = c
                    elif seen != c:
                        possible = False
                        break
            if not possible:
                break
        if possible:
            return k
    return n


def solve_part1(lines: list[str]) -> int:
    return sum(min_instructions(line.strip()) for line in lines if line.strip())


def solve_part2(lines: list[str]) -> int:
    giant_barcode = "".join(line.strip() for line in lines if line.strip())
    return min_instructions(giant_barcode)


def test_examples() -> None:
    example1 = [
        "rgbrgbrgbr",
        "?rv",
        "o??v???y",
        "??bg?v??",
        "??b?????",
        "???",
    ]
    expected_each = [3, 2, 5, 4, 1, 1]
    for b, exp in zip(example1, expected_each):
        got = min_instructions(b)
        assert got == exp, f"For {b}: expected {exp}, got {got}"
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


if __name__ == "__main__":
    test_examples()
    input_path = Path("inputs/day04/puzzle_input.txt")
    lines = input_path.read_text().splitlines()
    ans1 = solve_part1(lines)
    ans2 = solve_part2(lines)
    print(f"Part 1: {ans1}")
    print(f"Part 2: {ans2}")
