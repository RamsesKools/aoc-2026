"""Day 3: Foggy Forest.

Count the number of grid-aligned squares whose four corners are all trees (`#`).

A square with top row r1, bottom row r2 (r1 < r2) and side length s = r2 - r1
has corners at columns c and c + s in both rows r1 and r2. We count a square
when both columns c and c + s hold trees in both rows.

Perf trick: represent each row as a bitmask (bit c set when column c is a tree).
For a pair of rows (r1, r2) the columns that are trees in both are `both =
mask[r1] & mask[r2]`; the number of squares of side `s` is then the popcount of
`both & (both >> s)`, since bit k of that is set exactly when columns k and
k + s are trees in both rows.
"""
from __future__ import annotations

import os
import sys


def count_squares(grid: list[list[str]]) -> int:
    """Count grid-aligned squares whose four corners are all trees."""
    n = len(grid)
    if n == 0:
        return 0

    # Build a bitmask per row; bit c is set when column c holds a tree.
    masks = [0] * n
    for r, row in enumerate(grid):
        m = 0
        for c, ch in enumerate(row):
            if ch == "#":
                m |= 1 << c
        masks[r] = m

    total = 0
    for r1 in range(n):
        m1 = masks[r1]
        for r2 in range(r1 + 1, n):
            s = r2 - r1
            both = m1 & masks[r2]
            if both == 0:
                continue
            total += (both & (both >> s)).bit_count()
    return total


def count_rotated_squares(grid: list[list[str]]) -> int:
    """Count squares (any rotation) whose four corners are all trees.

    Any square is determined by a pair of opposite corners (one diagonal). Given
    a diagonal P=(x1,y1), Q=(x2,y2), the other two corners are the reflections of
    P and Q across the midpoint, which work out to:
        R = ((x1+x2+dy)/2, (y1+y2-dx)/2)
        S = ((x1+x2-dy)/2, (y1+y2+dx)/2)
    with dx = x2-x1, dy = y2-y1. Each square has exactly two diagonals, so every
    square is matched by two unordered corner-pairs; the count is half the number
    of pairs whose two remaining corners are also trees.
    """
    trees: set[tuple[int, int]] = set()
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch == "#":
                trees.add((x, y))
    pts = sorted(trees)
    m = len(pts)

    matches = 0
    for i in range(m):
        x1, y1 = pts[i]
        for j in range(i + 1, m):
            x2, y2 = pts[j]
            dx = x2 - x1
            dy = y2 - y1
            rxn = x1 + x2 + dy  # even iff (x1+x2-dy) is too, since they differ by 2*dy
            ryn = y1 + y2 - dx
            if (rxn & 1) or (ryn & 1):
                continue
            rx, ry = rxn // 2, ryn // 2
            sx, sy = (rxn - 2 * dy) // 2, (ryn + 2 * dx) // 2
            if (rx, ry) in trees and (sx, sy) in trees:
                matches += 1
    return matches // 2


# --- Examples from part1.md -------------------------------------------------

EXAMPLES = [
    (["#...#", ".....", ".....", ".....", "#...#"], 1),
    ([".#..#", ".....", ".....", ".#..#", "....."], 1),
    ([".....", ".....", ".##..", ".##..", "....."], 1),
    (["#.###", ".##.#", "##.##", ".#.#.", ".##.#"], 1),
    # each of these contains two squares
    (["#..#", ".##.", ".##.", "#..#"], 2),
    (["#...#", ".....", "..#.#", ".....", "#.#.#"], 2),
    (["#...#..", ".......", "..#...#", ".......", "#...#..", ".......", "..#...#"], 2),
    ([".##..", ".##.#", ".....", "#.##.", "..##."], 2),
    (["#.#.#", ".....", "#.#.#", ".....", "#.#.#"], 5),
    (["#####", "#####", "#####", "#####", "#####"], 30),
]

# Part Two examples: squares may be rotated.
EXAMPLES_ROTATED = [
    (["#...#", ".....", ".....", ".....", "#...#"], 1),
    ([".#...", "....#", ".....", "#....", "...#."], 1),
    (["..#..", ".....", "#...#", ".....", "..#.."], 1),
    (["....#..", ".......", "#......", ".......", "......#", ".......", "..#...."], 1),
    (["#..#..#", ".......", ".......", "#..#..#", ".......", ".......", "#..#..#"], 6),
    (["..#....", "....#..", ".#....#", "...#...", "#....#.", "..#....", "....#.."], 6),
    (["#.###", ".##.#", "##.##", ".#.#.", ".##.#"], 5),
    (["#######", "#######", "#######", "#######", "#######", "#######", "#######"], 196),
]


def run_tests() -> None:
    for grid, expected in EXAMPLES:
        got = count_squares(grid)
        assert got == expected, f"[part1] grid={grid!r} expected {expected} got {got}"
    for grid, expected in EXAMPLES_ROTATED:
        got = count_rotated_squares(grid)
        assert got == expected, f"[part2] grid={grid!r} expected {expected} got {got}"
    print(f"All {len(EXAMPLES) + len(EXAMPLES_ROTATED)} examples passed.")


def read_input() -> list[list[str]]:
    here = os.path.dirname(os.path.abspath(__file__))
    repo_root = os.path.abspath(os.path.join(here, "..", "..", ".."))
    path = os.path.join(repo_root, "inputs", "day03", "puzzle_input.txt")
    with open(path) as f:
        return [line.rstrip("\n") for line in f if line.strip() != ""]


def main() -> None:
    if "--test" in sys.argv:
        run_tests()
        return
    grid = read_input()
    if "--part1" in sys.argv:
        print(count_squares(grid))
    else:
        print(count_rotated_squares(grid))


if __name__ == "__main__":
    main()
