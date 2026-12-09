from pathlib import Path
import sys


def min_instructions(barcode: str) -> int:
    """Smallest period p such that a length-p instruction list can match all known colors."""
    n = len(barcode)
    for p in range(1, n + 1):
        ok = True
        for j in range(p):
            known = {barcode[i] for i in range(j, n, p) if barcode[i] != "?"}
            if len(known) > 1:
                ok = False
                break
        if ok:
            return p
    return n


def solve(text: str) -> int:
    return sum(min_instructions(line.strip()) for line in text.splitlines() if line.strip())


def solve_part2(text: str) -> int:
    barcode = "".join(text.split())
    return min_instructions(barcode)


def self_test() -> None:
    example2 = "rro??\n?g\n?g???\n??r?????\n??g?\n??\nyy?v?o\n???v\nb?g??\n?y??v?or\n????r?o\n??\n?????\n?r??v?r"
    assert solve_part2(example2) == 16, solve_part2(example2)

    examples = {
        "rgbrgbrgbr": 3,
        "?rv": 2,
        "o??v???y": 5,
        "??bg?v??": 4,
        "??b?????": 1,
        "???": 1,
    }
    for barcode, expected in examples.items():
        got = min_instructions(barcode)
        assert got == expected, f"{barcode}: expected {expected}, got {got}"
    assert solve("\n".join(examples)) == 16


if __name__ == "__main__":
    self_test()
    path = Path(__file__).resolve().parents[3] / "inputs" / "day04" / "puzzle_input.txt"
    if len(sys.argv) > 1:
        path = Path(sys.argv[1])
    text = path.read_text()
    print(solve(text))
    print(solve_part2(text))
