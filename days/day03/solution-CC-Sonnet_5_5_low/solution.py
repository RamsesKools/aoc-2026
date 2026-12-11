import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def parse(text: str) -> set[tuple[int, int]]:
    return {
        (r, c)
        for r, line in enumerate(text.split())
        for c, ch in enumerate(line)
        if ch == "#"
    }


def count_squares(text: str) -> int:
    trees = parse(text)
    size = max((max(p) for p in trees), default=0) + 1
    # Each square is counted once, from its top-left corner.
    return sum(
        (r, c + d) in trees and (r + d, c) in trees and (r + d, c + d) in trees
        for r, c in trees
        for d in range(1, size - max(r, c))
    )


def count_rotated_squares(text: str) -> int:
    trees = parse(text)
    found = 0
    for r, c in trees:
        for s, t in trees:
            dr, dc = s - r, t - c
            # Turn the edge 90 degrees to get the other two corners.
            if (dr or dc) and (s + dc, t - dr) in trees and (r + dc, c - dr) in trees:
                found += 1
    # Every square is found once from each of its four edges.
    return found // 4


def check_examples() -> None:
    md = (ROOT / "days/day03/part1.md").read_text()
    blocks = re.findall(r"```\n(.*?)```", md, re.S)
    got = [count_squares(b) for b in blocks]
    assert got == [1, 1, 1, 1, 2, 2, 2, 2, 5, 30], got

    md = (ROOT / "days/day03/part2.md").read_text()
    blocks = re.findall(r"```\n(.*?)```", md, re.S)
    got = [count_rotated_squares(b) for b in blocks]
    assert got == [1, 1, 1, 1, 6, 6, 5, 196], got


if __name__ == "__main__":
    check_examples()
    data = (ROOT / "inputs/day03/puzzle_input.txt").read_text()
    print("Part 1:", count_squares(data))
    print("Part 2:", count_rotated_squares(data))
