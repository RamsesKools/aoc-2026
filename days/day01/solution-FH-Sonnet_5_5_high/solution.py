import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def part1(text: str) -> int:
    counts = Counter(text.split())
    top = counts.most_common(4)
    if len(top) > 3 and top[2][1] == top[3][1]:
        print("WARNING: tie for third place", top, file=sys.stderr)
    result = 1
    for id_, _ in top[:3]:
        result *= int(id_)
    return result


def part2(text: str) -> int:
    counts = Counter(text.split())
    bottom = counts.most_common()[::-1]
    if len(bottom) > 3 and bottom[2][1] == bottom[3][1]:
        print("WARNING: tie for third least common", bottom[:5], file=sys.stderr)
    result = 1
    for id_, _ in bottom[:3]:
        result *= int(id_)
    return result


EXAMPLE = "57 57 55 57 76 78 57 45 43 78 43 76 43 78 57 45 57 76 43 43 76"

if __name__ == "__main__":
    assert part1(EXAMPLE) == 186276
    assert part2(EXAMPLE) == 193050
    data = (ROOT / "inputs/day01/puzzle_input.txt").read_text()
    print("Part 1:", part1(data))
    print("Part 2:", part2(data))
