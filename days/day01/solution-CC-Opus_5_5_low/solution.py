import sys
from collections import Counter
from pathlib import Path

EXAMPLE = "57 57 55 57 76 78 57 45 43 78 43 76 43 78 57 45 57 76 43 43 76"


def part1(text):
    c = Counter(text.split())
    top = c.most_common(4)
    assert len(top) < 4 or top[2][1] > top[3][1], "tie at third place"
    r = 1
    for k, _ in top[:3]:
        r *= int(k)
    return r


assert part1(EXAMPLE) == 186276
path = sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parents[3] / "inputs/day01/puzzle_input.txt"
text = Path(path).read_text()


def part2(text):
    c = sorted(Counter(text.split()).items(), key=lambda kv: kv[1])
    assert len(c) < 4 or c[2][1] < c[3][1], "tie at third least"
    r = 1
    for k, _ in c[:3]:
        r *= int(k)
    return r


assert part2(EXAMPLE) == 193050
print(sorted(Counter(text.split()).items(), key=lambda kv: kv[1])[:5])
print(part1(text))
print(part2(text))
