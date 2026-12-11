from itertools import combinations
from pathlib import Path


def parse_grid(text: str) -> list[str]:
    lines = [line.strip() for line in text.strip().splitlines() if line.strip()]
    if not lines:
        return []
    width = len(lines[0])
    assert all(len(line) == width for line in lines), "Grid rows must have equal width"
    return lines


def solve_part1(text: str) -> int:
    grid = parse_grid(text)
    rows = len(grid)
    masks = []
    for line in grid:
        mask = 0
        for c, ch in enumerate(line):
            if ch == "#":
                mask |= 1 << c
        masks.append(mask)

    total = 0
    for r1 in range(rows):
        m1 = masks[r1]
        if m1.bit_count() < 2:
            continue
        for r2 in range(r1 + 1, rows):
            common = m1 & masks[r2]
            if common:
                d = r2 - r1
                total += (common & (common >> d)).bit_count()
    return total


def solve_part1_sets(text: str) -> int:
    grid = parse_grid(text)
    trees = set()
    by_row: list[list[int]] = []
    for r, line in enumerate(grid):
        row_cols = []
        for c, ch in enumerate(line):
            if ch == "#":
                trees.add((r, c))
                row_cols.append(c)
        by_row.append(row_cols)

    total = 0
    for r, cols in enumerate(by_row):
        n = len(cols)
        for i in range(n):
            c1 = cols[i]
            for j in range(i + 1, n):
                c2 = cols[j]
                d = c2 - c1
                if (r + d, c1) in trees and (r + d, c2) in trees:
                    total += 1
    return total


def solve_part2(text: str) -> int:
    """Count all squares (any rotation) using canonical top-left clockwise edge in Q1 (dr >= 0, dc > 0)."""
    grid = parse_grid(text)
    pts = [
        (r, c)
        for r, line in enumerate(grid)
        for c, ch in enumerate(line)
        if ch == "#"
    ]
    pt_set = set(pts)
    n = len(pts)
    total = 0
    for i in range(n):
        r1, c1 = pts[i]
        for j in range(i + 1, n):
            r2, c2 = pts[j]
            # pts is sorted lexicographically, so r2 >= r1, and if r2 == r1 then c2 > c1.
            dc = c2 - c1
            if dc <= 0:
                continue
            dr = r2 - r1
            if (r2 + dc, c2 - dr) in pt_set and (r1 + dc, c1 - dr) in pt_set:
                total += 1
    return total


def solve_part2_bitmask(text: str) -> int:
    """Independent bitmask implementation iterating over bounding box size s = dr + dc."""
    grid = parse_grid(text)
    rows = len(grid)
    if rows == 0:
        return 0
    cols = len(grid[0])
    limit = min(rows, cols)
    masks = []
    for line in grid:
        mask = 0
        for c, ch in enumerate(line):
            if ch == "#":
                mask |= 1 << c
        masks.append(mask)

    total = 0
    for s in range(1, limit):
        for dr in range(s):
            dc = s - dr
            shift_p2 = dc - dr
            for r in range(rows - s):
                m0 = masks[r]
                if not m0:
                    continue
                m1 = masks[r + dr] >> dc
                common = m0 & m1
                if not common:
                    continue
                m3 = masks[r + dc] << dr
                common &= m3
                if not common:
                    continue
                if shift_p2 >= 0:
                    m2 = masks[r + s] >> shift_p2
                else:
                    m2 = masks[r + s] << (-shift_p2)
                common &= m2
                if common:
                    total += common.bit_count()
    return total


def solve_part2_bruteforce(text: str) -> int:
    """Exact O(N^4) geometric verification for small test grids."""
    grid = parse_grid(text)
    pts = [
        (r, c)
        for r, line in enumerate(grid)
        for c, ch in enumerate(line)
        if ch == "#"
    ]
    total = 0
    for quad in combinations(pts, 4):
        dists = sorted(
            (r1 - r2) ** 2 + (c1 - c2) ** 2
            for (r1, c1), (r2, c2) in combinations(quad, 2)
        )
        if (
            dists[0] > 0
            and dists[0] == dists[1] == dists[2] == dists[3]
            and dists[4] == dists[5] == 2 * dists[0]
        ):
            total += 1
    return total


EXAMPLES_PART1 = [
    (
        """
#...#
.....
.....
.....
#...#
""",
        1,
    ),
    (
        """
.#..#
.....
.....
.#..#
.....
""",
        1,
    ),
    (
        """
.....
.....
.##..
.##..
.....
""",
        1,
    ),
    (
        """
#.###
.##.#
##.##
.#.#.
.##.#
""",
        1,
    ),
    (
        """
#..#
.##.
.##.
#..#
""",
        2,
    ),
    (
        """
#...#
.....
..#.#
.....
#.#.#
""",
        2,
    ),
    (
        """
#...#..
.......
..#...#
.......
#...#..
.......
..#...#
""",
        2,
    ),
    (
        """
.##..
.##.#
.....
#.##.
..##.
""",
        2,
    ),
    (
        """
#.#.#
.....
#.#.#
.....
#.#.#
""",
        5,
    ),
    (
        """
#####
#####
#####
#####
#####
""",
        30,
    ),
]


EXAMPLES_PART2 = [
    (
        """
#...#
.....
.....
.....
#...#
""",
        1,
    ),
    (
        """
.#...
....#
.....
#....
...#.
""",
        1,
    ),
    (
        """
..#..
.....
#...#
.....
..#..
""",
        1,
    ),
    (
        """
....#..
.......
#......
.......
......#
.......
..#....
""",
        1,
    ),
    (
        """
#..#..#
.......
.......
#..#..#
.......
.......
#..#..#
""",
        6,
    ),
    (
        """
..#....
....#..
.#....#
...#...
#....#.
..#....
....#..
""",
        6,
    ),
    (
        """
#.###
.##.#
##.##
.#.#.
.##.#
""",
        5,
    ),
    (
        """
#######
#######
#######
#######
#######
#######
#######
""",
        196,
    ),
]


def run_tests() -> None:
    for idx, (grid_text, expected) in enumerate(EXAMPLES_PART1, 1):
        got1 = solve_part1(grid_text)
        got2 = solve_part1_sets(grid_text)
        assert got1 == expected, f"Part 1 Example {idx}: expected {expected}, got {got1}"
        assert got2 == expected, f"Part 1 Example {idx} (sets): expected {expected}, got {got2}"

    for idx, (grid_text, expected) in enumerate(EXAMPLES_PART2, 1):
        got1 = solve_part2(grid_text)
        got2 = solve_part2_bitmask(grid_text)
        got3 = solve_part2_bruteforce(grid_text)
        assert got1 == expected, f"Part 2 Example {idx}: expected {expected}, got {got1}"
        assert got2 == expected, f"Part 2 Example {idx} (bitmask): expected {expected}, got {got2}"
        assert got3 == expected, f"Part 2 Example {idx} (bruteforce): expected {expected}, got {got3}"


def main() -> None:
    run_tests()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day03" / "puzzle_input.txt"
    puzzle_text = input_path.read_text()

    ans1 = solve_part1(puzzle_text)
    assert ans1 == solve_part1_sets(puzzle_text)

    ans2 = solve_part2(puzzle_text)
    ans2_bitmask = solve_part2_bitmask(puzzle_text)
    assert ans2 == ans2_bitmask, f"Part 2 mismatch: {ans2} != {ans2_bitmask}"

    print(f"Part 1: {ans1}")
    print(f"Part 2: {ans2}")


if __name__ == "__main__":
    main()
