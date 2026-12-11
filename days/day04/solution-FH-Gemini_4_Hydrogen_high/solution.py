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


def build_pattern(barcode: str, p: int) -> str:
    chars = []
    for r in range(p):
        seen = None
        for i in range(r, len(barcode), p):
            if barcode[i] != "?":
                seen = barcode[i]
                break
        chars.append(seen if seen is not None else "r")
    return "".join(chars)


def solve_part1(lines: list[str]) -> int:
    return sum(min_instructions(line) for line in lines)


def solve_part2(lines: list[str]) -> int:
    giant_barcode = "".join(lines)
    return min_instructions(giant_barcode)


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

    example_p2_lines = [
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
    assert solve_part2(example_p2_lines) == 16


def verify_solution(barcode: str, p: int) -> None:
    pat = build_pattern(barcode, p)
    assert len(pat) == p
    for i, ch in enumerate(barcode):
        if ch != "?":
            assert pat[i % p] == ch, f"Mismatch at {i}"
    for smaller_p in range(1, p):
        has_conflict = False
        for r in range(smaller_p):
            seen = {barcode[i] for i in range(r, len(barcode), smaller_p) if barcode[i] != "?"}
            if len(seen) > 1:
                has_conflict = True
                break
        assert has_conflict, f"Smaller period {smaller_p} also works!"


def main() -> None:
    test_examples()
    input_path = Path("inputs/day04/puzzle_input.txt")
    lines = [line.strip() for line in input_path.read_text().splitlines() if line.strip()]
    p1 = solve_part1(lines)
    p2 = solve_part2(lines)
    verify_solution("".join(lines), p2)
    print("Part 1:", p1)
    print("Part 2:", p2)


if __name__ == "__main__":
    main()
