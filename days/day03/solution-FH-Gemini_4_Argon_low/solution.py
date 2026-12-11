from pathlib import Path


def parse_grid(text: str) -> list[str]:
    return [line.strip() for line in text.strip().splitlines() if line.strip()]


def solve_part1(text: str) -> int:
    grid = parse_grid(text)
    rows = len(grid)
    if rows == 0:
        return 0

    row_trees = [
        [c for c, ch in enumerate(row) if ch == "#"]
        for row in grid
    ]
    grid_bool = [
        [ch == "#" for ch in row]
        for row in grid
    ]

    count = 0
    for r1 in range(rows):
        trees = row_trees[r1]
        n = len(trees)
        for i in range(n):
            c1 = trees[i]
            for j in range(i + 1, n):
                c2 = trees[j]
                d = c2 - c1
                r2 = r1 + d
                if r2 >= rows:
                    break
                if grid_bool[r2][c1] and grid_bool[r2][c2]:
                    count += 1
    return count


def solve_part2(text: str) -> int:
    grid = parse_grid(text)
    rows = len(grid)
    if rows == 0:
        return 0
    cols = len(grid[0])

    # Every square on an integer lattice can be uniquely identified by its topmost corner
    # (or topmost-leftmost if two corners share the minimum row) and the edge vector
    # (dr, dc) with dr >= 0 and dc > 0.
    # Starting from p1 = (r1, c1):
    #   p2 = (r1 + dr, c1 + dc)
    #   p3 = (r1 + dc, c1 - dr)
    #   p4 = (r1 + dr + dc, c1 + dc - dr)
    trees = [
        (r, c)
        for r, row in enumerate(grid)
        for c, ch in enumerate(row)
        if ch == "#"
    ]
    grid_bool = [
        [ch == "#" for ch in row]
        for row in grid
    ]

    n = len(trees)
    count = 0
    for i in range(n):
        r1, c1 = trees[i]
        for j in range(i + 1, n):
            r2, c2 = trees[j]
            # Since trees is sorted by (r, c), r2 >= r1 is guaranteed.
            if c2 <= c1:
                continue
            dr = r2 - r1
            dc = c2 - c1

            r4 = r2 + dc
            if r4 >= rows:
                continue
            c3 = c1 - dr
            if c3 < 0:
                continue

            r3 = r1 + dc
            c4 = c2 - dr
            if grid_bool[r3][c3] and grid_bool[r4][c4]:
                count += 1
    return count


def run_tests() -> None:
    examples_1 = [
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
    for idx, ex in enumerate(examples_1):
        res = solve_part1(ex)
        assert res == 1, f"Part 1 Example 1.{idx} failed: got {res}, expected 1"

    examples_2 = [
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
    for idx, ex in enumerate(examples_2):
        res = solve_part1(ex)
        assert res == 2, f"Part 1 Example 2.{idx} failed: got {res}, expected 2"

    ex_5 = """
#.#.#
.....
#.#.#
.....
#.#.#
"""
    assert solve_part1(ex_5) == 5

    ex_30 = """
#####
#####
#####
#####
#####
"""
    assert solve_part1(ex_30) == 30

    p2_examples_1 = [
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
    for idx, ex in enumerate(p2_examples_1):
        res = solve_part2(ex)
        assert res == 1, f"Part 2 Example 1.{idx} failed: got {res}, expected 1"

    p2_examples_6 = [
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
    for idx, ex in enumerate(p2_examples_6):
        res = solve_part2(ex)
        assert res == 6, f"Part 2 Example 6.{idx} failed: got {res}, expected 6"

    p2_ex_5 = """
#.###
.##.#
##.##
.#.#.
.##.#
"""
    assert solve_part2(p2_ex_5) == 5

    p2_ex_196 = """
#######
#######
#######
#######
#######
#######
#######
"""
    assert solve_part2(p2_ex_196) == 196


if __name__ == "__main__":
    run_tests()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day03" / "puzzle_input.txt"
    puzzle_input = input_path.read_text()
    print(f"Part 1: {solve_part1(puzzle_input)}")
    print(f"Part 2: {solve_part2(puzzle_input)}")
