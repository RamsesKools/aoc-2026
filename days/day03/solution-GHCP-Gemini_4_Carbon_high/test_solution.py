from __future__ import annotations

import importlib.util
import itertools
import random
from pathlib import Path


def load_solution():
    sol_path = Path(__file__).resolve().parent / "solution.py"
    spec = importlib.util.spec_from_file_location("solution", sol_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def naive_part1(grid: list[str]) -> int:
    rows = len(grid)
    cols = len(grid[0]) if rows else 0
    count = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] != "#":
                continue
            for d in range(1, min(rows - r, cols - c)):
                if (
                    grid[r][c + d] == "#"
                    and grid[r + d][c] == "#"
                    and grid[r + d][c + d] == "#"
                ):
                    count += 1
    return count


EXAMPLES_PART1: list[tuple[str, int]] = [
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


def test_part1() -> None:
    sol = load_solution()
    for idx, (raw, expected) in enumerate(EXAMPLES_PART1, 1):
        grid = sol.parse_grid(raw)
        got = sol.solve_part1(grid)
        got_naive = naive_part1(grid)
        assert got == expected, f"Example {idx}: expected {expected}, got {got}"
        assert got == got_naive, f"Example {idx}: mismatch vs naive ({got} != {got_naive})"

    # Non-square rectangular grid test
    rect = sol.parse_grid(
        """
        #.#..#
        ......
        #.#..#
        #....#
        """
    )
    assert sol.solve_part1(rect) == naive_part1(rect) == 1

    # Cross-check on puzzle input
    input_path = (
        Path(__file__).resolve().parents[3] / "inputs" / "day03" / "puzzle_input.txt"
    )
    puzzle_grid = sol.parse_grid(input_path.read_text(encoding="utf-8"))
    ans_fast = sol.solve_part1(puzzle_grid)
    ans_naive = naive_part1(puzzle_grid)
    assert ans_fast == ans_naive, f"Puzzle input mismatch: {ans_fast} != {ans_naive}"
    print(f"All Part 1 tests passed! Verified puzzle answer: {ans_fast}")


EXAMPLES_PART2: list[tuple[str, int]] = [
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


def bruteforce_4tuples_part2(grid: list[str]) -> int:
    pts = [
        (r, c)
        for r, row in enumerate(grid)
        for c, ch in enumerate(row)
        if ch == "#"
    ]
    count = 0
    for p0, p1, p2, p3 in itertools.combinations(pts, 4):
        quad = (p0, p1, p2, p3)
        dists = sorted(
            (quad[i][0] - quad[j][0]) ** 2 + (quad[i][1] - quad[j][1]) ** 2
            for i in range(4)
            for j in range(i + 1, 4)
        )
        if (
            dists[0] > 0
            and dists[0] == dists[1] == dists[2] == dists[3]
            and dists[4] == dists[5] == 2 * dists[0]
        ):
            count += 1
    return count


def naive_tree_pairs_part2(grid: list[str]) -> int:
    pts = [
        (r, c)
        for r, row in enumerate(grid)
        for c, ch in enumerate(row)
        if ch == "#"
    ]
    pt_set = set(pts)
    count = 0
    n = len(pts)
    for i in range(n):
        r0, c0 = pts[i]
        for j in range(i + 1, n):
            r1, c1 = pts[j]
            if c1 > c0:
                a = r1 - r0
                b = c1 - c0
                if (r0 + b, c0 - a) in pt_set and (r1 + b, c1 - a) in pt_set:
                    count += 1
    return count


def test_part2() -> None:
    sol = load_solution()
    for idx, (raw, expected) in enumerate(EXAMPLES_PART2, 1):
        grid = sol.parse_grid(raw)
        got = sol.solve_part2(grid)
        got_pairs = naive_tree_pairs_part2(grid)
        got_bf = bruteforce_4tuples_part2(grid)
        assert got == expected, f"Part 2 Example {idx}: expected {expected}, got {got}"
        assert got == got_pairs == got_bf, (
            f"Part 2 Example {idx} mismatch: {got}, {got_pairs}, {got_bf}"
        )

    # Randomized stress tests against 4-tuple Euclidean distance oracle
    rng = random.Random(20261203)
    for rows in range(1, 9):
        for cols in range(1, 9):
            for density in (0.2, 0.5, 0.8):
                grid = [
                    "".join("#" if rng.random() < density else "." for _ in range(cols))
                    for _ in range(rows)
                ]
                got = sol.solve_part2(grid)
                got_bf = bruteforce_4tuples_part2(grid)
                assert got == got_bf, (
                    f"Random {rows}x{cols} mismatch: {got} != {got_bf}"
                )

    # Cross-check on puzzle input
    input_path = (
        Path(__file__).resolve().parents[3] / "inputs" / "day03" / "puzzle_input.txt"
    )
    puzzle_grid = sol.parse_grid(input_path.read_text(encoding="utf-8"))
    ans_fast = sol.solve_part2(puzzle_grid)
    ans_pairs = naive_tree_pairs_part2(puzzle_grid)
    assert ans_fast == ans_pairs, (
        f"Part 2 puzzle input mismatch: {ans_fast} != {ans_pairs}"
    )
    print(f"All Part 2 tests passed! Verified puzzle answer: {ans_fast}")


if __name__ == "__main__":
    test_part1()
    test_part2()
