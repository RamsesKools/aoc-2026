from pathlib import Path


def min_period(barcode: str) -> int:
    n = len(barcode)
    known = [(i, ch) for i, ch in enumerate(barcode) if ch != "?"]
    if len(known) <= 1:
        return 1
    for p in range(1, n + 1):
        seen: dict[int, str] = {}
        valid = True
        for i, ch in known:
            r = i % p
            prev = seen.get(r)
            if prev is None:
                seen[r] = ch
            elif prev != ch:
                valid = False
                break
        if valid:
            return p
    return n


def solve_part1(lines: list[str]) -> int:
    return sum(min_period(line.strip()) for line in lines if line.strip())


def solve_part2(lines: list[str]) -> int:
    giant = "".join(line.strip() for line in lines if line.strip())
    return min_period(giant)


def main() -> None:
    example1 = [
        "rgbrgbrgbr",
        "?rv",
        "o??v???y",
        "??bg?v??",
        "??b?????",
        "???",
    ]
    ex1_periods = [min_period(s) for s in example1]
    assert ex1_periods == [3, 2, 5, 4, 1, 1], f"Unexpected example1 periods: {ex1_periods}"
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
    assert solve_part2(example2) == 16, f"Unexpected example2 period: {solve_part2(example2)}"

    input_path = Path("inputs/day04/puzzle_input.txt")
    lines = [line.strip() for line in input_path.read_text().splitlines() if line.strip()]
    giant = "".join(lines)
    known_count = sum(1 for ch in giant if ch != "?")
    print(f"Lines: {len(lines)}, giant len: {len(giant)}, known chars: {known_count}")
    print(f"Part 1: {solve_part1(lines)}")
    print(f"Part 2: {solve_part2(lines)}")


if __name__ == "__main__":
    main()
