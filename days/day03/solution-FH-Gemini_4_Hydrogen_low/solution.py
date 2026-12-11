from pathlib import Path


def count_squares(grid: list[str]) -> int:
    rows = len(grid)
    if rows == 0:
        return 0
    cols = len(grid[0])
    count = 0
    for r in range(rows):
        row_r = grid[r]
        for c in range(cols):
            if row_r[c] != "#":
                continue
            limit = min(rows - 1 - r, cols - 1 - c)
            for d in range(1, limit + 1):
                if (
                    row_r[c + d] == "#"
                    and grid[r + d][c] == "#"
                    and grid[r + d][c + d] == "#"
                ):
                    count += 1
    return count


def count_all_squares(grid: list[str]) -> int:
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
    for r, c in trees:
        # dr >= 0, dc > 0
        # corners: (r, c), (r+dr, c+dc), (r+dr+dc, c+dc-dr), (r+dc, c-dr)
        max_dc = min(cols - 1 - c, rows - 1 - r)
        for dc in range(1, max_dc + 1):
            r4 = r + dc
            max_dr = min(c, rows - 1 - r4)
            # Note: c + dc - dr >= 0 is always true if dr <= c + dc,
            # and c - dr >= 0 requires dr <= c.
            # Also r + dr + dc < rows requires dr <= rows - 1 - r - dc = rows - 1 - r4.
            # Also c + dc <= cols - 1 is already ensured by max_dc.
            # Wait: what if c + dc - dr >= cols? Since dr >= 0, c + dc - dr <= c + dc < cols.
            # What about r + dr < rows? Since dc >= 1, r + dr < r + dr + dc < rows.
            for dr in range(0, max_dr + 1):
                if (
                    grid[r + dr][c + dc] == "#"
                    and grid[r4][c - dr] == "#"
                    and grid[r4 + dr][c + dc - dr] == "#"
                ):
                    count += 1
    return count


def test_examples() -> None:
    one_square = [
        ["#...#", ".....", ".....", ".....", "#...#"],
        [".#..#", ".....", ".....", ".#..#", "....."],
        [".....", ".....", ".##..", ".##..", "....."],
        ["#.###", ".##.#", "##.##", ".#.#.", ".##.#"],
    ]
    for g in one_square:
        assert count_squares(g) == 1, f"Expected 1, got {count_squares(g)}"

    two_squares = [
        ["#..#", ".##.", ".##.", "#..#"],
        ["#...#", ".....", "..#.#", ".....", "#.#.#"],
        ["#...#..", ".......", "..#...#", ".......", "#...#..", ".......", "..#...#"],
        [".##..", ".##.#", ".....", "#.##.", "..##."],
    ]
    for g in two_squares:
        assert count_squares(g) == 2, f"Expected 2, got {count_squares(g)}"

    five_squares = ["#.#.#", ".....", "#.#.#", ".....", "#.#.#"]
    assert count_squares(five_squares) == 5

    thirty_squares = ["#####"] * 5
    assert count_squares(thirty_squares) == 30

    # Part 2 examples
    p2_one = [
        ["#...#", ".....", ".....", ".....", "#...#"],
        [".#...", "....#", ".....", "#....", "...#."],
        ["..#..", ".....", "#...#", ".....", "..#.."],
        ["....#..", ".......", "#......", ".......", "......#", ".......", "..#...."],
    ]
    for g in p2_one:
        assert count_all_squares(g) == 1, f"Expected 1, got {count_all_squares(g)}"

    p2_six = [
        ["#..#..#", ".......", ".......", "#..#..#", ".......", ".......", "#..#..#"],
        ["..#....", "....#..", ".#....#", "...#...", "#....#.", "..#....", "....#.."],
    ]
    for g in p2_six:
        assert count_all_squares(g) == 6, f"Expected 6, got {count_all_squares(g)}"

    p2_five = ["#.###", ".##.#", "##.##", ".#.#.", ".##.#"]
    assert count_all_squares(p2_five) == 5

    p2_196 = ["#######"] * 7
    assert count_all_squares(p2_196) == 196


def main() -> None:
    test_examples()
    input_path = Path("inputs/day03/puzzle_input.txt")
    grid = [line for line in input_path.read_text().splitlines() if line]
    print(f"Grid size: {len(grid)}x{len(grid[0])}")
    print(f"Part 1: {count_squares(grid)}")
    print(f"Part 2: {count_all_squares(grid)}")


if __name__ == "__main__":
    main()
