from pathlib import Path


def min_instructions(barcode: str) -> int:
    n = len(barcode)
    known = [(i, ch) for i, ch in enumerate(barcode) if ch != "?"]
    if not known:
        return 1

    for k in range(1, n + 1):
        seen: dict[int, str] = {}
        valid = True
        for i, ch in known:
            r = i % k
            prev = seen.get(r)
            if prev is None:
                seen[r] = ch
            elif prev != ch:
                valid = False
                break
        if valid:
            return k
    return n


def solve_part1(lines: list[str]) -> int:
    return sum(min_instructions(line) for line in lines if line)


def solve_part2(lines: list[str]) -> int:
    return min_instructions("".join(lines))


def test_examples() -> None:
    example1 = [
        ("rgbrgbrgbr", 3),
        ("?rv", 2),
        ("o??v???y", 5),
        ("??bg?v??", 4),
        ("??b?????", 1),
        ("???", 1),
    ]
    for barcode, expected in example1:
        actual = min_instructions(barcode)
        assert actual == expected, f"{barcode}: expected {expected}, got {actual}"
    assert solve_part1([b for b, _ in example1]) == 16

    example2_lines = [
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
    assert (
        "".join(example2_lines)
        == "rro???g?g?????r???????g???yy?v?o???vb?g???y??v?or????r?o????????r??v?r"
    )
    assert solve_part2(example2_lines) == 16


if __name__ == "__main__":
    test_examples()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day04" / "puzzle_input.txt"
    lines = [line.strip() for line in input_path.read_text().splitlines() if line.strip()]
    print(f"Part 1: {solve_part1(lines)}")
    print(f"Part 2: {solve_part2(lines)}")
