from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def min_period(code: str) -> int:
    n = len(code)
    for p in range(1, n + 1):
        ok = True
        for r in range(p):
            known = set(code[r::p]) - {"?"}
            if len(known) > 1:
                ok = False
                break
        if ok:
            return p
    return n


def part1(text: str) -> int:
    return sum(min_period(line) for line in text.split() if line)


def part2(text: str) -> int:
    return min_period("".join(text.split()))


EXAMPLE2 = "rro??\n?g\n?g???\n??r?????\n??g?\n??\nyy?v?o\n???v\nb?g??\n?y??v?or\n????r?o\n??\n?????\n?r??v?r\n"
EXAMPLE = "rgbrgbrgbr\n?rv\no??v???y\n??bg?v??\n??b?????\n???\n"

if __name__ == "__main__":
    assert part1(EXAMPLE) == 16, part1(EXAMPLE)
    assert part2(EXAMPLE2) == 16, part2(EXAMPLE2)
    data = (ROOT / "inputs/day04/puzzle_input.txt").read_text()
    print("Part 1:", part1(data))
    print("Part 2:", part2(data))
