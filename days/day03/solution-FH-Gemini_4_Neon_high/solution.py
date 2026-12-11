from pathlib import Path


def parse_grid(text: str) -> list[str]:
    return [line.strip() for line in text.strip().splitlines() if line.strip()]


def count_grid_aligned_squares(grid: list[str]) -> int:
    rows = len(grid)
    if rows == 0:
        return 0

    count = 0
    for r in range(rows):
        row = grid[r]
        tree_cols = [c for c, ch in enumerate(row) if ch == "#"]
        n = len(tree_cols)
        for i in range(n):
            c1 = tree_cols[i]
            for j in range(i + 1, n):
                c2 = tree_cols[j]
                d = c2 - c1
                r2 = r + d
                if r2 < rows and grid[r2][c1] == "#" and grid[r2][c2] == "#":
                    count += 1
    return count


def count_grid_aligned_squares_bruteforce(grid: list[str]) -> int:
    rows = len(grid)
    cols = len(grid[0]) if rows else 0
    count = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] != "#":
                continue
            max_d = min(rows - 1 - r, cols - 1 - c)
            for d in range(1, max_d + 1):
                if (
                    grid[r][c + d] == "#"
                    and grid[r + d][c] == "#"
                    and grid[r + d][c + d] == "#"
                ):
                    count += 1
    return count


def count_all_squares(grid: list[str]) -> int:
    """Count all squares (axis-aligned or rotated) via canonical directed edge.

    Every square has a unique directed edge (A -> B) in its positively oriented
    cycle with dr = r2 - r1 > 0 and dc = c2 - c1 >= 0. The remaining two vertices
    are C = (r2 - dc, c2 + dr) and D = (r1 - dc, c1 + dr).
    """
    rows = len(grid)
    if rows == 0:
        return 0
    cols = len(grid[0])

    trees = [
        (r, c)
        for r in range(rows)
        for c in range(cols)
        if grid[r][c] == "#"
    ]

    count = 0
    n = len(trees)
    for i in range(n):
        r1, c1 = trees[i]
        for j in range(i + 1, n):
            r2, c2 = trees[j]
            dr = r2 - r1
            if dr == 0:
                continue
            dc = c2 - c1
            if dc < 0:
                continue
            r3 = r2 - dc
            c3 = c2 + dr
            r4 = r1 - dc
            c4 = c1 + dr
            if (
                0 <= r4 < rows
                and 0 <= c4 < cols
                and 0 <= r3 < rows
                and 0 <= c3 < cols
                and grid[r4][c4] == "#"
                and grid[r3][c3] == "#"
            ):
                count += 1
    return count


def count_all_squares_via_diagonals(grid: list[str]) -> int:
    """Independent verification counting squares by unordered diagonal pairs."""
    rows = len(grid)
    if rows == 0:
        return 0
    cols = len(grid[0])

    trees = [
        (r, c)
        for r in range(rows)
        for c in range(cols)
        if grid[r][c] == "#"
    ]

    double_count = 0
    n = len(trees)
    for i in range(n):
        r1, c1 = trees[i]
        for j in range(i + 1, n):
            r2, c2 = trees[j]
            dr = r2 - r1
            dc = c2 - c1
            if (dr + dc) & 1:
                continue
            sr = r1 + r2
            sc = c1 + c2
            r3 = (sr - dc) >> 1
            c3 = (sc + dr) >> 1
            r4 = (sr + dc) >> 1
            c4 = (sc - dr) >> 1
            if (
                0 <= r3 < rows
                and 0 <= c3 < cols
                and 0 <= r4 < rows
                and 0 <= c4 < cols
                and grid[r3][c3] == "#"
                and grid[r4][c4] == "#"
            ):
                double_count += 1
    assert double_count % 2 == 0
    return double_count // 2


def solve_part1(text: str) -> int:
    return count_grid_aligned_squares(parse_grid(text))


def solve_part2(text: str) -> int:
    return count_all_squares(parse_grid(text))


def run_tests() -> None:
    examples_part1 = [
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

    for idx, (ex, expected) in enumerate(examples_part1, 1):
        grid = parse_grid(ex)
        got1 = count_grid_aligned_squares(grid)
        got2 = count_grid_aligned_squares_bruteforce(grid)
        assert got1 == expected, f"Part 1 Example {idx}: got {got1}, expected {expected}"
        assert got2 == expected, f"Part 1 Example {idx} (bf): got {got2}, expected {expected}"
    print(f"All {len(examples_part1)} Part 1 examples passed.")

    examples_part2 = [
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

    for idx, (ex, expected) in enumerate(examples_part2, 1):
        grid = parse_grid(ex)
        got1 = count_all_squares(grid)
        got2 = count_all_squares_via_diagonals(grid)
        assert got1 == expected, f"Part 2 Example {idx}: got {got1}, expected {expected}"
        assert got2 == expected, f"Part 2 Example {idx} (diag): got {got2}, expected {expected}"
    print(f"All {len(examples_part2)} Part 2 examples passed.")


def main() -> None:
    run_tests()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day03" / "puzzle_input.txt"
    text = input_path.read_text()
    grid = parse_grid(text)

    ans1 = count_grid_aligned_squares(grid)
    ans1_bf = count_grid_aligned_squares_bruteforce(grid)
    assert ans1 == ans1_bf, f"Part 1 mismatch: {ans1} vs {ans1_bf}"
    print(f"Part 1: {ans1}")

    ans2 = count_all_squares(grid)
    ans2_diag = count_all_squares_via_diagonals(grid)
    assert ans2 == ans2_diag, f"Part 2 mismatch: {ans2} vs {ans2_diag}"
    print(f"Part 2: {ans2}")


if __name__ == "__main__":
    main()
