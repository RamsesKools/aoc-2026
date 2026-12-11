from collections import Counter
from math import prod
from pathlib import Path

EXAMPLE = """\
57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76
"""


def parse(text: str) -> list[int]:
    return [int(line) for line in text.splitlines() if line.strip()]


def part1(ids: list[int]) -> int:
    counts = Counter(ids)
    top3 = [item for item, _ in counts.most_common(3)]
    return prod(top3)


def part2(ids: list[int]) -> int:
    counts = Counter(ids)
    bottom3 = [item for item, _ in counts.most_common()[-3:]]
    return prod(bottom3)


def main() -> None:
    assert part1(parse(EXAMPLE)) == 186276
    assert part2(parse(EXAMPLE)) == 193050

    input_path = Path("inputs/day01/puzzle_input.txt")
    ids = parse(input_path.read_text())
    counts = Counter(ids)
    print("Top 5 counts:", counts.most_common(5))
    print("Bottom 5 counts:", counts.most_common()[-5:])
    print("Part 1:", part1(ids))
    print("Part 2:", part2(ids))


if __name__ == "__main__":
    main()
