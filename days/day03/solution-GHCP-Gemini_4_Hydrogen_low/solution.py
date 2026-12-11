from pathlib import Path


def count_squares(grid: list[str]) -> int:
    rows = len(grid)
    if rows == 0:
        return 0
    cols = len(grid[0])

    # Precompute tree column indices per row
    row_trees: list[list[int]] = []
    tree_set: set[tuple[int, int]] = set()
    for r, line in enumerate(grid):
        cols_in_row = [c for c, ch in enumerate(line) if ch == "#"]
        row_trees.append(cols_in_row)
        for c in cols_in_row:
            tree_set.add((r, c))

    count = 0
    for r in range(rows):
        ts = row_trees[r]
        n = len(ts)
        for i in range(n):
            c1 = ts[i]
            for j in range(i + 1, n):
                c2 = ts[j]
                d = c2 - c1
                r2 = r + d
                if r2 >= rows:
                    break
                if (r2, c1) in tree_set and (r2, c2) in tree_set:
                    count += 1
    return count


def count_all_squares(grid: list[str]) -> int:
    trees = [
        (r, c)
        for r, line in enumerate(grid)
        for c, ch in enumerate(line)
        if ch == "#"
    ]
    tree_set = set(trees)

    count = 0
    for r1, c1 in trees:
        for r2, c2 in trees:
            if (r1, c1) == (r2, c2):
                continue
            dr = r2 - r1
            dc = c2 - c1
            # Rotate (dr, dc) by 90 degrees: (dc, -dr)
            p3 = (r2 + dc, c2 - dr)
            if p3 in tree_set:
                p4 = (r1 + dc, c1 - dr)
                if p4 in tree_set:
                    count += 1

    assert count % 4 == 0
    return count // 4


def test_part1_examples() -> None:
    examples_1 = [
        [
            "#...#",
            ".....",
            ".....",
            ".....",
            "#...#",
        ],
        [
            ".#..#",
            ".....",
            ".....",
            ".#..#",
            ".....",
        ],
        [
            ".....",
            ".....",
            ".##..",
            ".##..",
            ".....",
        ],
        [
            "#.###",
            ".##.#",
            "##.##",
            ".#.#.",
            ".##.#",
        ],
    ]
    for ex in examples_1:
        assert count_squares(ex) == 1, f"Expected 1 for {ex}"

    examples_2 = [
        [
            "#..#",
            ".##.",
            ".##.",
            "#..#",
        ],
        [
            "#...#",
            ".....",
            "..#.#",
            ".....",
            "#.#.#",
        ],
        [
            "#...#..",
            ".......",
            "..#...#",
            ".......",
            "#...#..",
            ".......",
            "..#...#",
        ],
        [
            ".##..",
            ".##.#",
            ".....",
            "#.##.",
            "..##.",
        ],
    ]
    for ex in examples_2:
        assert count_squares(ex) == 2, f"Expected 2 for {ex}"

    example_5 = [
        "#.#.#",
        ".....",
        "#.#.#",
        ".....",
        "#.#.#",
    ]
    assert count_squares(example_5) == 5

    example_30 = [
        "#####",
        "#####",
        "#####",
        "#####",
        "#####",
    ]
    assert count_squares(example_30) == 30


def test_part2_examples() -> None:
    examples_1 = [
        [
            "#...#",
            ".....",
            ".....",
            ".....",
            "#...#",
        ],
        [
            ".#...",
            "....#",
            ".....",
            "#....",
            "...#.",
        ],
        [
            "..#..",
            ".....",
            "#...#",
            ".....",
            "..#..",
        ],
        [
            "....#..",
            ".......",
            "#......",
            ".......",
            "......#",
            ".......",
            "..#....",
        ],
    ]
    for ex in examples_1:
        assert count_all_squares(ex) == 1, f"Expected 1 for {ex}"

    examples_6 = [
        [
            "#..#..#",
            ".......",
            ".......",
            "#..#..#",
            ".......",
            ".......",
            "#..#..#",
        ],
        [
            "..#....",
            "....#..",
            ".#....#",
            "...#...",
            "#....#.",
            "..#....",
            "....#..",
        ],
    ]
    for ex in examples_6:
        assert count_all_squares(ex) == 6, f"Expected 6 for {ex}"

    example_5 = [
        "#.###",
        ".##.#",
        "##.##",
        ".#.#.",
        ".##.#",
    ]
    assert count_all_squares(example_5) == 5

    example_196 = ["#######"] * 7
    assert count_all_squares(example_196) == 196


def main() -> None:
    test_part1_examples()
    test_part2_examples()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day03" / "puzzle_input.txt"
    grid = [line.rstrip("\n") for line in input_path.read_text().splitlines() if line.strip()]
    print("Part 1:", count_squares(grid))
    print("Part 2:", count_all_squares(grid))


if __name__ == "__main__":
    main()
