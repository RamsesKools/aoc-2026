from pathlib import Path


def parse_grid(text: str) -> list[str]:
    return [line.strip() for line in text.strip().splitlines() if line.strip()]


def solve_part1(text: str) -> int:
    grid = parse_grid(text)
    h = len(grid)
    row_trees = [[c for c, ch in enumerate(row) if ch == "#"] for row in grid]

    count = 0
    for r in range(h):
        cols = row_trees[r]
        n_cols = len(cols)
        for i in range(n_cols):
            c1 = cols[i]
            for j in range(i + 1, n_cols):
                c2 = cols[j]
                s = c2 - c1
                r2 = r + s
                if r2 < h and grid[r2][c1] == "#" and grid[r2][c2] == "#":
                    count += 1
    return count


def solve_part2(text: str) -> int:
    grid = parse_grid(text)
    h = len(grid)
    w = len(grid[0]) if h else 0
    trees = [(r, c) for r in range(h) for c in range(w) if grid[r][c] == "#"]
    n = len(trees)

    count = 0
    for i in range(n):
        r1, c1 = trees[i]
        for j in range(i + 1, n):
            r2, c2 = trees[j]
            dr = r2 - r1
            dc = c2 - c1
            # Every square has a unique directed edge with dr >= 0 and dc > 0.
            # Since trees are sorted by (r, c) and j > i, we already have dr >= 0.
            if dc <= 0:
                continue
            r3 = r2 + dc
            c3 = c2 - dr
            if 0 <= r3 < h and 0 <= c3 < w and grid[r3][c3] == "#":
                r4 = r1 + dc
                c4 = c1 - dr
                if 0 <= r4 < h and 0 <= c4 < w and grid[r4][c4] == "#":
                    count += 1
    return count


def run_tests() -> None:
    examples_p1_1 = [
        """
#...#
.....
.....
.....
#...#
""",
        """
.#..#
.....
.....
.#..#
.....
""",
        """
.....
.....
.##..
.##..
.....
""",
        """
#.###
.##.#
##.##
.#.#.
.##.#
""",
    ]
    for idx, ex in enumerate(examples_p1_1):
        res = solve_part1(ex)
        assert res == 1, f"Part 1 Example 1.{idx} failed: expected 1, got {res}"

    examples_p1_2 = [
        """
#..#
.##.
.##.
#..#
""",
        """
#...#
.....
..#.#
.....
#.#.#
""",
        """
#...#..
.......
..#...#
.......
#...#..
.......
..#...#
""",
        """
.##..
.##.#
.....
#.##.
..##.
""",
    ]
    for idx, ex in enumerate(examples_p1_2):
        res = solve_part1(ex)
        assert res == 2, f"Part 1 Example 2.{idx} failed: expected 2, got {res}"

    ex_p1_5 = """
#.#.#
.....
#.#.#
.....
#.#.#
"""
    assert solve_part1(ex_p1_5) == 5

    ex_p1_30 = """
#####
#####
#####
#####
#####
"""
    assert solve_part1(ex_p1_30) == 30

    # Part 2 examples
    examples_p2_1 = [
        """
#...#
.....
.....
.....
#...#
""",
        """
.#...
....#
.....
#....
...#.
""",
        """
..#..
.....
#...#
.....
..#..
""",
        """
....#..
.......
#......
.......
......#
.......
..#....
""",
    ]
    for idx, ex in enumerate(examples_p2_1):
        res = solve_part2(ex)
        assert res == 1, f"Part 2 Example 1.{idx} failed: expected 1, got {res}"

    examples_p2_6 = [
        """
#..#..#
.......
.......
#..#..#
.......
.......
#..#..#
""",
        """
..#....
....#..
.#....#
...#...
#....#.
..#....
....#..
""",
    ]
    for idx, ex in enumerate(examples_p2_6):
        res = solve_part2(ex)
        assert res == 6, f"Part 2 Example 6.{idx} failed: expected 6, got {res}"

    ex_p2_5 = """
#.###
.##.#
##.##
.#.#.
.##.#
"""
    assert solve_part2(ex_p2_5) == 5, f"Part 2 Example 5 failed: got {solve_part2(ex_p2_5)}"

    ex_p2_196 = """
#######
#######
#######
#######
#######
#######
#######
"""
    assert solve_part2(ex_p2_196) == 196, f"Part 2 Example 196 failed: got {solve_part2(ex_p2_196)}"

    print("All Part 1 and Part 2 tests passed!")


def main() -> None:
    run_tests()
    input_path = Path("inputs/day03/puzzle_input.txt")
    text = input_path.read_text()
    ans1 = solve_part1(text)
    ans2 = solve_part2(text)
    print(f"Part 1: {ans1}")
    print(f"Part 2: {ans2}")


if __name__ == "__main__":
    main()
