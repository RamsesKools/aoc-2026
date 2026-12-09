from pathlib import Path


def count_squares(grid: list[str]) -> int:
    height = len(grid)
    width = len(grid[0])
    trees = [
        (row, col)
        for row in range(height)
        for col in range(width)
        if grid[row][col] == "#"
    ]

    squares: set[frozenset[tuple[int, int]]] = set()
    for index, (row1, col1) in enumerate(trees):
        for row2, col2 in trees[index + 1 :]:
            dr = row2 - row1
            dc = col2 - col1

            if (dr - dc) % 2 != 0:
                continue

            row_sum = row1 + row2
            col_sum = col1 + col2

            other1_row = (row_sum + dc) // 2
            other1_col = (col_sum - dr) // 2
            other2_row = (row_sum - dc) // 2
            other2_col = (col_sum + dr) // 2

            if (
                0 <= other1_row < height
                and 0 <= other1_col < width
                and 0 <= other2_row < height
                and 0 <= other2_col < width
                and grid[other1_row][other1_col] == "#"
                and grid[other2_row][other2_col] == "#"
            ):
                squares.add(
                    frozenset(
                        (
                            (row1, col1),
                            (row2, col2),
                            (other1_row, other1_col),
                            (other2_row, other2_col),
                        )
                    )
                )

    return len(squares)


def test_examples() -> None:
    examples = [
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

    for text, expected in examples:
        actual = count_squares(text.splitlines())
        assert actual == expected, (actual, expected)


def canonical_square_count(grid: list[str]) -> int:
    height = len(grid)
    width = len(grid[0])
    squares: set[frozenset[tuple[int, int]]] = set()

    for row in range(height):
        for col in range(width):
            for dr in range(-height + 1, height):
                for dc in range(-width + 1, width):
                    if dr == dc == 0:
                        continue

                    corner2_row = row + dr
                    corner2_col = col + dc
                    corner4_row = row - dc
                    corner4_col = col + dr
                    corner3_row = corner2_row - dc
                    corner3_col = corner2_col + dr

                    corners = (
                        (row, col),
                        (corner2_row, corner2_col),
                        (corner3_row, corner3_col),
                        (corner4_row, corner4_col),
                    )
                    if all(
                        0 <= r < height
                        and 0 <= c < width
                        and grid[r][c] == "#"
                        for r, c in corners
                    ):
                        squares.add(frozenset(corners))

    return len(squares)


def test_random_cross_check() -> None:
    import random

    random.seed(2026)
    for height in range(1, 7):
        for width in range(1, 7):
            for _ in range(30):
                grid = [
                    "".join(random.choice(".#") for _ in range(width))
                    for _ in range(height)
                ]
                assert count_squares(grid) == canonical_square_count(grid)


def main() -> None:
    test_examples()
    test_random_cross_check()
    repo_root = Path(__file__).resolve().parents[3]
    puzzle_input = repo_root / "inputs" / "day03" / "puzzle_input.txt"
    grid = puzzle_input.read_text().splitlines()
    print(count_squares(grid))


if __name__ == "__main__":
    main()
