from pathlib import Path

INPUT_PATH = Path(__file__).resolve().parents[3] / "inputs" / "day04" / "puzzle_input.txt"


COLORS = ("r", "o", "y", "g", "b", "v")


def parse_input(text: str) -> list[str]:
    return [line.strip() for line in text.splitlines() if line.strip()]


def min_instructions(barcode: str) -> int:
    n = len(barcode)
    if n <= 1:
        return 1

    # Bitset conflict check: bit i of mask[c] is 1 iff barcode[i] == c.
    # A period k is valid iff no two indices at distance d = m * k have different known colors.
    masks = {c: 0 for c in COLORS}
    all_known = 0
    for i, ch in enumerate(barcode):
        if ch != "?":
            bit = 1 << i
            masks[ch] |= bit
            all_known |= bit

    if all_known == 0:
        return 1

    not_masks = [(masks[c], all_known ^ masks[c]) for c in COLORS if masks[c]]

    # Cache whether shift d has any color conflict.
    conflict_cache: dict[int, bool] = {}

    def has_conflict(d: int) -> bool:
        res = conflict_cache.get(d)
        if res is None:
            res = any(((m << d) & nm) != 0 for m, nm in not_masks)
            conflict_cache[d] = res
        return res

    for k in range(1, n + 1):
        if not any(has_conflict(d) for d in range(k, n, k)):
            return k
    return n


def solve_part1(barcodes: list[str]) -> int:
    return sum(min_instructions(b) for b in barcodes)


def solve_part2(barcodes: list[str]) -> int:
    return min_instructions("".join(barcodes))


def run_tests() -> None:
    example1 = """
rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???
"""
    barcodes1 = parse_input(example1)
    expected_per_line = [3, 2, 5, 4, 1, 1]
    actual_per_line = [min_instructions(b) for b in barcodes1]
    assert actual_per_line == expected_per_line, (actual_per_line, expected_per_line)
    assert solve_part1(barcodes1) == 16

    example2 = """
rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r
"""
    barcodes2 = parse_input(example2)
    joined2 = "".join(barcodes2)
    assert joined2 == "rro???g?g?????r???????g???yy?v?o???vb?g???y??v?or????r?o????????r??v?r"
    assert solve_part2(barcodes2) == 16


def main() -> None:
    run_tests()
    barcodes = parse_input(INPUT_PATH.read_text())
    print("Part 1:", solve_part1(barcodes))
    print("Part 2:", solve_part2(barcodes))


if __name__ == "__main__":
    main()
