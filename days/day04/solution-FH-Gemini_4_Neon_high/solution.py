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


def min_instructions_bitmask(barcode: str) -> int:
    n = len(barcode)
    masks: dict[str, int] = {}
    all_known = 0
    for idx, ch in enumerate(barcode):
        if ch != "?":
            bit = 1 << idx
            all_known |= bit
            masks[ch] = masks.get(ch, 0) | bit
    if not masks:
        return 1
    items = [(mask, all_known ^ mask) for mask in masks.values()]
    bad = bytearray(n)
    for d in range(1, n):
        for mask, other in items:
            if (mask << d) & other:
                bad[d] = 1
                break
    for k in range(1, n + 1):
        if not any(bad[d] for d in range(k, n, k)):
            return k
    return n


def solve_part1(lines: list[str]) -> int:
    return sum(min_instructions(line) for line in lines)


def solve_part2(lines: list[str]) -> int:
    giant_barcode = "".join(lines)
    return min_instructions_bitmask(giant_barcode)


def verify_period(barcode: str, k: int) -> None:
    n = len(barcode)
    pattern = []
    for r in range(k):
        chars = {barcode[i] for i in range(r, n, k) if barcode[i] != "?"}
        assert len(chars) <= 1, f"Period {k} has conflict at residue {r}"
        pattern.append(next(iter(chars)) if chars else "r")
    printed = ("".join(pattern) * ((n + k - 1) // k))[:n]
    for a, b in zip(barcode, printed):
        assert a == "?" or a == b


def run_tests() -> None:
    example1 = [
        "rgbrgbrgbr",
        "?rv",
        "o??v???y",
        "??bg?v??",
        "??b?????",
        "???",
    ]
    expected1 = [3, 2, 5, 4, 1, 1]
    assert [min_instructions(b) for b in example1] == expected1
    assert [min_instructions_bitmask(b) for b in example1] == expected1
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
    giant_example2 = "".join(example2)
    assert min_instructions(giant_example2) == 16
    assert min_instructions_bitmask(giant_example2) == 16
    assert solve_part2(example2) == 16
    verify_period(giant_example2, 16)


def main() -> None:
    run_tests()
    input_path = Path("inputs/day04/puzzle_input.txt")
    lines = [line.strip() for line in input_path.read_text().splitlines() if line.strip()]

    part1 = solve_part1(lines)
    part2 = solve_part2(lines)

    giant = "".join(lines)
    assert min_instructions(giant) == part2
    verify_period(giant, part2)

    print(f"Part 1: {part1}")
    print(f"Part 2: {part2}")


if __name__ == "__main__":
    main()
