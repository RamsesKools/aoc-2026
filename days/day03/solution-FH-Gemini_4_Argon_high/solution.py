from pathlib import Path


def solve_part1(text: str) -> int:
    grid = [line.strip() for line in text.strip().splitlines() if line.strip()]
    rows = len(grid)
    tree_cols = [[c for c, ch in enumerate(row) if ch == "#"] for row in grid]

    count = 0
    for r in range(rows):
        tcols = tree_cols[r]
        n = len(tcols)
        for i in range(n):
            c1 = tcols[i]
            for j in range(i + 1, n):
                c2 = tcols[j]
                s = c2 - c1
                r2 = r + s
                if r2 >= rows:
                    break
                if grid[r2][c1] == "#" and grid[r2][c2] == "#":
                    count += 1
    return count


def solve_part2(text: str) -> int:
    grid = [line.strip() for line in text.strip().splitlines() if line.strip()]
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0

    # Every square in Z^2 has a unique lexicographically smallest vertex P0 = (r, c),
    # and a unique adjacent vertex P1 = (r + dr, c + dc) with dr >= 0 and dc > 0.
    # The other two vertices are P2 = (r + dr + dc, c + dc - dr) and P3 = (r + dc, c - dr).
    trees = [
        (r, c)
        for r, row in enumerate(grid)
        for c, ch in enumerate(row)
        if ch == "#"
    ]
    tree_set = set(trees)

    count = 0
    n = len(trees)
    for i in range(n):
        r, c = trees[i]
        for j in range(i + 1, n):
            r1, c1 = trees[j]
            dc = c1 - c
            if dc <= 0:
                continue
            dr = r1 - r
            # P2 = (r + dr + dc, c + dc - dr), P3 = (r + dc, c - dr)
            r2 = r1 + dc
            if r2 >= rows:
                continue
            c3 = c - dr
            if c3 < 0:
                continue
            c2 = c1 - dr
            if c2 < 0 or c2 >= cols:
                continue
            r3 = r + dc
            if (r2, c2) in tree_set and (r3, c3) in tree_set:
                count += 1
    return count


def test_examples() -> None:
    one_square_examples = [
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
    for idx, ex in enumerate(one_square_examples):
        assert solve_part1(ex) == 1, f"Failed P1 1-square example {idx}"

    two_square_examples = [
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
    for idx, ex in enumerate(two_square_examples):
        assert solve_part1(ex) == 2, f"Failed P1 2-square example {idx}"

    ex5 = """
#.#.#
.....
#.#.#
.....
#.#.#
"""
    assert solve_part1(ex5) == 5, "Failed P1 5-square example"

    ex30 = """
#####
#####
#####
#####
#####
"""
    assert solve_part1(ex30) == 30, "Failed P1 30-square example"

    p2_one_square_examples = [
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
    for idx, ex in enumerate(p2_one_square_examples):
        assert solve_part2(ex) == 1, f"Failed P2 1-square example {idx}"

    p2_six_square_examples = [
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
    for idx, ex in enumerate(p2_six_square_examples):
        assert solve_part2(ex) == 6, f"Failed P2 6-square example {idx}"

    p2_ex5 = """
#.###
.##.#
##.##
.#.#.
.##.#
"""
    assert solve_part2(p2_ex5) == 5, "Failed P2 5-square example"

    p2_ex196 = """
#######
#######
#######
#######
#######
#######
#######
"""
    assert solve_part2(p2_ex196) == 196, "Failed P2 196-square example"


if __name__ == "__main__":
    test_examples()
    input_path = Path("inputs/day03/puzzle_input.txt")
    puzzle_text = input_path.read_text(encoding="utf-8")
    ans1 = solve_part1(puzzle_text)
    ans2 = solve_part2(puzzle_text)
    print(f"Part 1: {ans1}")
    print(f"Part 2: {ans2}")
