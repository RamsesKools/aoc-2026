from pathlib import Path

INPUT_PATH = Path(__file__).resolve().parents[3] / "inputs" / "day03" / "puzzle_input.txt"


def parse_grid(text: str) -> list[str]:
    lines = [line.strip() for line in text.strip().splitlines() if line.strip()]
    if not lines:
        return []
    width = len(lines[0])
    for line in lines:
        assert len(line) == width, f"Inconsistent row length: {len(line)} != {width}"
        assert set(line) <= {"#", "."}, f"Unexpected characters in row: {set(line)}"
    return lines


def solve_part1(grid: list[str]) -> int:
    rows = len(grid)
    if rows == 0:
        return 0
    cols = len(grid[0])

    count = 0
    for r in range(rows):
        row_r = grid[r]
        tree_cols = [c for c, ch in enumerate(row_r) if ch == "#"]
        for i, c1 in enumerate(tree_cols):
            for c2 in tree_cols[i + 1 :]:
                d = c2 - c1
                r2 = r + d
                if r2 < rows and grid[r2][c1] == "#" and grid[r2][c2] == "#":
                    count += 1
    return count


def solve_part1_bruteforce(grid: list[str]) -> int:
    rows = len(grid)
    if rows == 0:
        return 0
    cols = len(grid[0])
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


def solve_part2(grid: list[str]) -> int:
    rows = len(grid)
    if rows == 0:
        return 0
    cols = len(grid[0])

    trees = [(r, c) for r in range(rows) for c in range(cols) if grid[r][c] == "#"]
    count = 0
    for i, (r1, c1) in enumerate(trees):
        for r2, c2 in trees[i + 1 :]:
            if c2 <= c1:
                continue
            dr = r2 - r1
            dc = c2 - c1
            r3 = r2 + dc
            c4 = c1 - dr
            if r3 < rows and c4 >= 0:
                if grid[r1 + dc][c4] == "#" and grid[r3][c2 - dr] == "#":
                    count += 1
    return count


def solve_part2_all_pairs(grid: list[str]) -> int:
    rows = len(grid)
    if rows == 0:
        return 0
    cols = len(grid[0])

    trees = [(r, c) for r in range(rows) for c in range(cols) if grid[r][c] == "#"]
    tree_set = set(trees)
    directed_count = 0
    for r1, c1 in trees:
        for r2, c2 in trees:
            if r1 == r2 and c1 == c2:
                continue
            dr = r2 - r1
            dc = c2 - c1
            if (r1 - dc, c1 + dr) in tree_set and (r2 - dc, c2 + dr) in tree_set:
                directed_count += 1
    assert directed_count % 4 == 0, f"Expected multiple of 4, got {directed_count}"
    return directed_count // 4


def run_tests() -> None:
    part1_examples: list[tuple[str, int]] = [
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

    for idx, (raw, expected) in enumerate(part1_examples, 1):
        grid = parse_grid(raw)
        got = solve_part1(grid)
        got_bf = solve_part1_bruteforce(grid)
        assert got == expected, f"Part 1 example {idx}: expected {expected}, got {got}"
        assert got_bf == expected, f"Part 1 example {idx} (bf): expected {expected}, got {got_bf}"

    part2_examples: list[tuple[str, int]] = [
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

    for idx, (raw, expected) in enumerate(part2_examples, 1):
        grid = parse_grid(raw)
        got = solve_part2(grid)
        got_all = solve_part2_all_pairs(grid)
        assert got == expected, f"Part 2 example {idx}: expected {expected}, got {got}"
        assert got_all == expected, f"Part 2 example {idx} (all): expected {expected}, got {got_all}"


def main() -> None:
    run_tests()
    grid = parse_grid(INPUT_PATH.read_text())
    ans1 = solve_part1(grid)
    ans1_bf = solve_part1_bruteforce(grid)
    assert ans1 == ans1_bf, f"Part 1 mismatch: {ans1} != {ans1_bf}"
    print(f"Part 1: {ans1}")

    ans2 = solve_part2(grid)
    ans2_all = solve_part2_all_pairs(grid)
    assert ans2 == ans2_all, f"Part 2 mismatch: {ans2} != {ans2_all}"
    print(f"Part 2: {ans2}")


if __name__ == "__main__":
    main()
