from pathlib import Path


def min_instructions(barcode: str) -> int:
    n = len(barcode)
    for k in range(1, n + 1):
        valid = True
        for r in range(k):
            seen = None
            for i in range(r, n, k):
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
            return k
    return n


def solve_part1(lines: list[str]) -> int:
    return sum(min_instructions(line) for line in lines if line)


def solve_part2(lines: list[str]) -> int:
    return min_instructions("".join(line.strip() for line in lines if line.strip()))


def test_examples() -> None:
    examples_p1 = [
        ("rgbrgbrgbr", 3),
        ("?rv", 2),
        ("o??v???y", 5),
        ("??bg?v??", 4),
        ("??b?????", 1),
        ("???", 1),
    ]
    for barcode, expected in examples_p1:
        actual = min_instructions(barcode)
        assert actual == expected, f"{barcode}: expected {expected}, got {actual}"
    assert solve_part1([b for b, _ in examples_p1]) == 16

    example_p2 = [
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
    assert solve_part2(example_p2) == 16


def main() -> None:
    test_examples()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day04" / "puzzle_input.txt"
    lines = input_path.read_text().splitlines()
    print(f"Part 1: {solve_part1(lines)}")
    print(f"Part 2: {solve_part2(lines)}")


if __name__ == "__main__":
    main()
