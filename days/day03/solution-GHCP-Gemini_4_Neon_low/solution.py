from pathlib import Path


def parse_grid(text: str) -> list[str]:
    return [line.strip() for line in text.strip().splitlines() if line.strip()]


def solve_part1(text: str) -> int:
    grid = parse_grid(text)
    rows = len(grid)
    count = 0
    for r, row in enumerate(grid):
        trees = [c for c, ch in enumerate(row) if ch == "#"]
        for i in range(len(trees)):
            c1 = trees[i]
            for j in range(i + 1, len(trees)):
                c2 = trees[j]
                s = c2 - c1
                r2 = r + s
                if r2 < rows and grid[r2][c1] == "#" and grid[r2][c2] == "#":
                    count += 1
    return count


def solve_part2(text: str) -> int:
    grid = parse_grid(text)
    rows = len(grid)
    cols = len(grid[0]) if rows else 0

    by_parity: tuple[list[tuple[int, int]], list[tuple[int, int]]] = ([], [])
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch == "#":
                by_parity[(r + c) & 1].append((r, c))

    count = 0
    for pts in by_parity:
        n = len(pts)
        for i in range(n):
            r1, c1 = pts[i]
            for j in range(i + 1, n):
                r2, c2 = pts[j]
                dr = r2 - r1
                dc = c2 - c1
                r3 = (r1 + r2 - dc) >> 1
                c3 = (c1 + c2 + dr) >> 1
                if 0 <= r3 < rows and 0 <= c3 < cols and grid[r3][c3] == "#":
                    r4 = (r1 + r2 + dc) >> 1
                    c4 = (c1 + c2 - dr) >> 1
                    if 0 <= r4 < rows and 0 <= c4 < cols and grid[r4][c4] == "#":
                        count += 1
    return count // 2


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
        assert res == 1, f"examples_1[{idx}] expected 1, got {res}"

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
        assert res == 2, f"examples_2[{idx}] expected 2, got {res}"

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
    print("Part 1 tests passed!")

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
        assert res == 1, f"p2_examples_1[{idx}] expected 1, got {res}"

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
        assert res == 6, f"p2_examples_6[{idx}] expected 6, got {res}"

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
    print("Part 2 tests passed!")


def main() -> None:
    run_tests()
    input_path = Path("inputs/day03/puzzle_input.txt")
    text = input_path.read_text()
    print(f"Part 1: {solve_part1(text)}")
    print(f"Part 2: {solve_part2(text)}")


if __name__ == "__main__":
    main()
