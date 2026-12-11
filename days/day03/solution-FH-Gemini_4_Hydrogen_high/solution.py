from pathlib import Path


def parse_grid(text: str) -> list[str]:
    return [line.strip() for line in text.strip().splitlines() if line.strip()]


def count_axis_aligned_squares(grid: list[str]) -> int:
    height = len(grid)
    if height == 0:
        return 0
    row_trees = [[c for c, ch in enumerate(row) if ch == "#"] for row in grid]

    total = 0
    for r in range(height):
        cols = row_trees[r]
        n = len(cols)
        for i in range(n):
            c1 = cols[i]
            for j in range(i + 1, n):
                c2 = cols[j]
                r2 = r + (c2 - c1)
                if r2 < height and grid[r2][c1] == "#" and grid[r2][c2] == "#":
                    total += 1
    return total


def count_all_squares(grid: list[str]) -> int:
    height = len(grid)
    if height == 0:
        return 0
    width = len(grid[0])
    pts = [(r, c) for r in range(height) for c in range(width) if grid[r][c] == "#"]
    is_tree = [[ch == "#" for ch in row] for row in grid]

    total = 0
    n = len(pts)
    for i in range(n):
        r1, c1 = pts[i]
        for j in range(i + 1, n):
            r2, c2 = pts[j]
            dc = c2 - c1
            if dc <= 0:
                continue
            dr = r2 - r1
            r3 = r1 + dc
            c3 = c1 - dr
            if not (0 <= r3 < height and 0 <= c3 < width and is_tree[r3][c3]):
                continue
            r4 = r2 + dc
            c4 = c2 - dr
            if 0 <= r4 < height and 0 <= c4 < width and is_tree[r4][c4]:
                total += 1
    return total


def solve_part1(text: str) -> int:
    return count_axis_aligned_squares(parse_grid(text))


def solve_part2(text: str) -> int:
    return count_all_squares(parse_grid(text))


def run_tests() -> None:
    # Part 1 examples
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
    for idx, ex in enumerate(one_square_examples, 1):
        res = solve_part1(ex)
        assert res == 1, f"Part 1 1-square example {idx} failed: got {res}"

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
    for idx, ex in enumerate(two_square_examples, 1):
        res = solve_part1(ex)
        assert res == 2, f"Part 1 2-square example {idx} failed: got {res}"

    assert solve_part1("""
    #.#.#
    .....
    #.#.#
    .....
    #.#.#
    """) == 5

    assert solve_part1("""
    #####
    #####
    #####
    #####
    #####
    """) == 30

    # Part 2 examples
    p2_one_square = [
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
    for idx, ex in enumerate(p2_one_square, 1):
        res = solve_part2(ex)
        assert res == 1, f"Part 2 1-square example {idx} failed: got {res}"

    p2_six_squares = [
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
    for idx, ex in enumerate(p2_six_squares, 1):
        res = solve_part2(ex)
        assert res == 6, f"Part 2 6-square example {idx} failed: got {res}"

    assert solve_part2("""
    #.###
    .##.#
    ##.##
    .#.#.
    .##.#
    """) == 5

    assert solve_part2("""
    #######
    #######
    #######
    #######
    #######
    #######
    #######
    """) == 196


def main() -> None:
    run_tests()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day03" / "puzzle_input.txt"
    text = input_path.read_text(encoding="utf-8")
    grid = parse_grid(text)
    print(f"Part 1: {count_axis_aligned_squares(grid)}")
    print(f"Part 2: {count_all_squares(grid)}")


if __name__ == "__main__":
    main()
