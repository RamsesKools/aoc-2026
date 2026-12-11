from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def shortest(code: str) -> int:
    """Smallest period whose residue classes each hold at most one known color."""
    for p in range(1, len(code) + 1):
        if all(len(set(code[i::p]) - {"?"}) <= 1 for i in range(p)):
            return p
    return 0


def part1(text: str) -> int:
    return sum(shortest(line.strip()) for line in text.split())


def part2(text: str) -> int:
    return shortest("".join(text.split()))


assert part1("rgbrgbrgbr\n?rv\no??v???y\n??bg?v??\n??b?????\n???") == 16
assert part2("""rro??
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
?r??v?r""") == 16

if __name__ == "__main__":
    text = (ROOT / "inputs/day04/puzzle_input.txt").read_text()
    assert set(text) <= set("roygbv?\n")
    print("Part 1:", part1(text))
    print("Part 2:", part2(text))
