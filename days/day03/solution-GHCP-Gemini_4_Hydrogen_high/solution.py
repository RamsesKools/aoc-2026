from pathlib import Path


def parse_grid(text: str) -> list[str]:
    return [line.strip() for line in text.strip().splitlines() if line.strip()]


def count_grid_aligned_squares(text: str) -> int:
    grid = parse_grid(text)
    if not grid:
        return 0
    rows = len(grid)
    cols = len(grid[0])

    row_trees: list[list[int]] = [
        [c for c, ch in enumerate(row) if ch == "#"] for row in grid
    ]

    count = 0
    for r in range(rows):
        trees = row_trees[r]
        n = len(trees)
        for i in range(n):
            c1 = trees[i]
            for j in range(i + 1, n):
                c2 = trees[j]
                d = c2 - c1
                r2 = r + d
                if r2 < rows and c2 < cols:
                    if grid[r2][c1] == "#" and grid[r2][c2] == "#":
                        count += 1
    return count


def count_all_squares(text: str) -> int:
    grid = parse_grid(text)
    if not grid:
        return 0
    rows = len(grid)
    cols = len(grid[0])

    trees = [(r, c) for r in range(rows) for c in range(cols) if grid[r][c] == "#"]
    n = len(trees)

    count = 0
    for i in range(n):
        r, c = trees[i]
        max_r2 = min(rows - 1, r + c)
        for j in range(i + 1, n):
            r2, c2 = trees[j]
            if r2 > max_r2:
                break
            dc = c2 - c
            if dc <= 0:
                continue
            dr = r2 - r
            r3 = r2 + dc
            if r3 < rows and grid[r + dc][c - dr] == "#" and grid[r3][c2 - dr] == "#":
                count += 1
    return count


def run_tests() -> None:
    part1_examples = [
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
    for idx, (grid_text, expected) in enumerate(part1_examples, 1):
        actual = count_grid_aligned_squares(grid_text)
        assert actual == expected, f"Part 1 example {idx}: expected {expected}, got {actual}"

    part2_examples = [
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
    for idx, (grid_text, expected) in enumerate(part2_examples, 1):
        actual = count_all_squares(grid_text)
        assert actual == expected, f"Part 2 example {idx}: expected {expected}, got {actual}"


def main() -> None:
    run_tests()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day03" / "puzzle_input.txt"
    puzzle_input = input_path.read_text(encoding="utf-8")
    print(f"Part 1: {count_grid_aligned_squares(puzzle_input)}")
    print(f"Part 2: {count_all_squares(puzzle_input)}")


if __name__ == "__main__":
    main()
