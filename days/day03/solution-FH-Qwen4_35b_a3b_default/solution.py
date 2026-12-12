"""Advent of Code 2026, day 3 (Foggy Forest): count squares of trees.

Part one counts grid-aligned squares (sides parallel to the rows and columns),
part two allows any rotation. Both count a square once per size and position;
the puzzle's filled 5x5 example (30 squares = 16 + 9 + 4 + 1) confirms that
every size counts, and the filled 7x7 example (196 = 14^2) the same for
rotated squares.
"""

import sys
from itertools import combinations
from pathlib import Path

INPUT = Path(__file__).resolve().parents[3] / "inputs" / "day03" / "puzzle_input.txt"

PART_ONE_EXAMPLES = [
    ("#...#\n.....\n.....\n.....\n#...#", 1),
    (".#..#\n.....\n.....\n.#..#\n.....", 1),
    (".....\n.....\n.##..\n.##..\n.....", 1),
    ("#.###\n.##.#\n##.##\n.#.#.\n.##.#", 1),
    ("#..#\n.##.\n.##.\n#..#", 2),
    ("#...#\n.....\n..#.#\n.....\n#.#.#", 2),
    ("#...#..\n.......\n..#...#\n.......\n#...#..\n.......\n..#...#", 2),
    (".##..\n.##.#\n.....\n#.##.\n..##.", 2),
    ("#.#.#\n.....\n#.#.#\n.....\n#.#.#", 5),
    ("#####\n#####\n#####\n#####\n#####", 30),
]

PART_TWO_EXAMPLES = [
    ("#...#\n.....\n.....\n.....\n#...#", 1),
    (".#...\n....#\n.....\n#....\n...#.", 1),
    ("..#..\n.....\n#...#\n.....\n..#..", 1),
    ("....#..\n.......\n#......\n.......\n......#\n.......\n..#....", 1),
    ("#..#..#\n.......\n.......\n#..#..#\n.......\n.......\n#..#..#", 6),
    ("..#....\n....#..\n.#....#\n...#...\n#....#.\n..#....\n....#..", 6),
    ("#.###\n.##.#\n##.##\n.#.#.\n.##.#", 5),
    ("#######\n#######\n#######\n#######\n#######\n#######\n#######", 196),
]


def parse(text: str) -> set[tuple[int, int]]:
    """Map puzzle text to the set of (row, col) tree cells."""
    return {
        (r, c)
        for r, line in enumerate(text.split("\n"))
        for c, ch in enumerate(line)
        if ch == "#"
    }


def count_aligned(trees: set[tuple[int, int]]) -> int:
    """Part one: squares with sides along the grid."""
    height = max(r for r, _ in trees) + 1
    width = max(c for _, c in trees) + 1
    total = 0
    for r in range(height):
        for c in range(width):
            if (r, c) not in trees:
                continue
            side = 1
            while r + side < height and c + side < width:
                if ((r, c + side) in trees and (r + side, c) in trees
                        and (r + side, c + side) in trees):
                    total += 1
                side += 1
    return total


def count_aligned_pairs(trees: set[tuple[int, int]]) -> int:
    """Slow reference for part one, via tree pairs as a diagonal."""
    hits = 0
    for (r1, c1), (r2, c2) in combinations(sorted(trees), 2):
        if r1 != r2 and c1 != c2 and abs(r2 - r1) == abs(c2 - c1):
            if (r1, c2) in trees and (r2, c1) in trees:
                hits += 1
    return hits // 2


def count_rotated(trees: set[tuple[int, int]]) -> int:
    """Part two: squares of any rotation, via tree pairs as a diagonal.

    For a diagonal A-B the other two corners sit at a quarter turn from the
    midpoint, which lands on whole cells only when the row and column gaps
    share a parity. Every square is found once per diagonal, so the count is
    halved.
    """
    points = sorted(trees)
    total = 0
    for i, (r1, c1) in enumerate(points):
        for r2, c2 in points[i + 1:]:
            u, v = r2 - r1, c2 - c1
            if (u + v) % 2:
                continue  # the other corners would fall between cells
            if ((r1 + (u + v) // 2, c1 + (v - u) // 2) in trees
                    and (r1 + (u - v) // 2, c1 + (v + u) // 2) in trees):
                total += 1
    return total // 2


def count_rotated_edges(trees: set[tuple[int, int]]) -> int:
    """Slow reference for part two, via tree pairs as a directed edge.

    Both orders are tried, so each square is found once per directed edge and
    the count is quartered.
    """
    points = sorted(trees)
    hits = 0
    for r1, c1 in points:
        for r2, c2 in points:
            if (r1, c1) == (r2, c2):
                continue
            # Turn the edge a quarter turn to grow the square off to one side.
            er, ec = r2 - r1, c2 - c1
            if (r2 - ec, c2 + er) in trees and (r1 - ec, c1 + er) in trees:
                hits += 1
    return hits // 4


def main() -> None:
    for text, expected in PART_ONE_EXAMPLES:
        got = count_aligned(parse(text))
        if got != expected:
            sys.exit(f"part one example failed: expected {expected}, got {got}\n{text}")
    print(f"part one: all {len(PART_ONE_EXAMPLES)} examples pass")

    for text, expected in PART_TWO_EXAMPLES:
        got = count_rotated(parse(text))
        if got != expected:
            sys.exit(f"part two example failed: expected {expected}, got {got}\n{text}")
    print(f"part two: all {len(PART_TWO_EXAMPLES)} examples pass")

    text = INPUT.read_text()
    trees = parse(text)
    widths = {len(line) for line in text.splitlines()}
    assert len(widths) == 1, f"ragged map, widths {sorted(widths)}"
    print(f"map: {len(text.splitlines())}x{widths.pop()}, {len(trees)} trees")

    answer = count_aligned(trees)
    assert answer == count_aligned_pairs(trees), "part one methods disagree"
    print(f"part one: {answer}")

    rotated = count_rotated(trees)
    assert rotated == count_rotated_edges(trees), "part two methods disagree"
    print(f"part two: {rotated}")


if __name__ == "__main__":
    main()
