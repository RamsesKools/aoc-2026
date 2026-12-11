from collections import Counter
from math import prod
from pathlib import Path

INPUT = Path(__file__).resolve().parents[3] / "inputs" / "day01" / "puzzle_input.txt"
EXAMPLE = "57\n57\n55\n57\n76\n78\n57\n45\n43\n78\n43\n76\n43\n78\n57\n45\n57\n76\n43\n43\n76\n"


def counts(text: str) -> Counter:
    return Counter(line.strip() for line in text.splitlines() if line.strip())


def part1(text: str) -> int:
    return prod(int(i) for i, _ in counts(text).most_common(3))


def part2(text: str) -> int:
    c = counts(text)
    ordered = sorted(c.items(), key=lambda kv: kv[1])
    # Check for ties at the cut-off, which would make the answer ambiguous.
    if len(ordered) > 3 and ordered[2][1] == ordered[3][1]:
        raise ValueError("tie at third place")
    return prod(int(i) for i, _ in ordered[:3])


if __name__ == "__main__":
    assert part1(EXAMPLE) == 186276
    assert part2(EXAMPLE) == 193050, part2(EXAMPLE)
    print("examples ok")
    text = INPUT.read_text()
    print("part1:", part1(text))
    print("part2:", part2(text))
