"""Advent of Code 2026 Day 3: Foggy Forest — count grid-aligned squares
whose four corners are all trees."""

from pathlib import Path

INPUT = Path(__file__).resolve().parents[3] / "inputs" / "day03" / "puzzle_input.txt"


def count_squares(grid: list[str]) -> int:
    """Count squares whose four corners are all trees ('#').

    Each square is counted once by its top edge: for every pair of trees
    in the same row, the square with that pair as its top edge extends
    downward by the pair's horizontal distance.
    """
    rows = len(grid)
    cols = max((len(r) for r in grid), default=0)
    tree = [[c == "#" for c in row.ljust(cols, ".")] for row in grid]

    total = 0
    for r in range(rows):
        trees = [c for c in range(cols) if tree[r][c]]
        for i, c1 in enumerate(trees):
            for c2 in trees[i + 1:]:
                d = c2 - c1
                r2 = r + d
                if r2 < rows and tree[r2][c1] and tree[r2][c2]:
                    total += 1
    return total


EXAMPLES = [
    ("""#...#
.....
.....
.....
#...#""", 1),
    (""".#..#
.....
.....
.#..#
.....""", 1),
    (""".....
.....
.##..
.##..
.....""", 1),
    ("""#.###
.##.#
##.##
.#.#.
.##.#""", 1),
    ("""#..#
.##.
.##.
#..#""", 2),
    ("""#...#
.....
..#.#
.....
#.#.#""", 2),
    ("""#...#..
.......
..#...#
.......
#...#..
.......
..#...#""", 2),
    (""".##..
.##.#
.....
#.##.
..##.""", 2),
    ("""#.#.#
.....
#.#.#
.....
#.#.#""", 5),
    ("""#####
#####
#####
#####
#####""", 30),
]


def count_squares_rotated(grid: list[str]) -> int:
    """Count squares (any rotation) whose four corners are all trees.

    For every ordered pair of trees (p, q) the square with edge p->q is
    completed by rotating the edge vector 90 degrees. Each square is
    generated exactly four times this way (once per edge), so divide by 4.
    """
    cols = max((len(r) for r in grid), default=0)
    tree_set = {
        (r, c)
        for r, row in enumerate(grid)
        for c, ch in enumerate(row.ljust(cols, "."))
        if ch == "#"
    }
    trees = sorted(tree_set)

    total = 0
    for r1, c1 in trees:
        for r2, c2 in trees:
            if (r1, c1) == (r2, c2):
                continue
            # rotate edge vector (r2-r1, c2-c1) by 90 degrees: (x, y) -> (-y, x)
            dr = -(c2 - c1)
            dc = r2 - r1
            if (r2 + dr, c2 + dc) in tree_set and (r1 + dr, c1 + dc) in tree_set:
                total += 1
    return total // 4


EXAMPLES_ROTATED = [
    ("""#...#
.....
.....
.....
#...#""", 1),
    (""".#...
....#
.....
#....
...#.""", 1),
    ("""..#..
.....
#...#
.....
..#..""", 1),
    ("""....#..
.......
#......
.......
......#
.......
..#....""", 1),
    ("""#..#..#
.......
.......
#..#..#
.......
.......
#..#..#""", 6),
    ("""..#....
....#..
.#....#
...#...
#....#.
..#....
....#..""", 6),
    ("""#.###
.##.#
##.##
.#.#.
.##.#""", 5),
    ("""#######
#######
#######
#######
#######
#######
#######""", 196),
]


def main() -> None:
    for grid, expected in EXAMPLES:
        got = count_squares(grid.split("\n"))
        assert got == expected, f"part 1 example failed: expected {expected}, got {got}"
    print("Part 1 examples pass.")

    for grid, expected in EXAMPLES_ROTATED:
        got = count_squares_rotated(grid.split("\n"))
        assert got == expected, f"part 2 example failed: expected {expected}, got {got}"
    print("Part 2 examples pass.")

    grid = INPUT.read_text().splitlines()
    print(f"Answer part 1: {count_squares(grid)}")
    print(f"Answer part 2: {count_squares_rotated(grid)}")


if __name__ == "__main__":
    main()