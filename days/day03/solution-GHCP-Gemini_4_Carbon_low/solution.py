from pathlib import Path


def parse_grid(text: str) -> list[str]:
    return [line.strip() for line in text.strip().splitlines() if line.strip()]


def solve_part1(text: str) -> int:
    grid = parse_grid(text)
    rows = len(grid)
    cols = len(grid[0]) if rows else 0

    row_trees = [[c for c, ch in enumerate(row) if ch == "#"] for row in grid]
    row_sets = [set(cols_list) for cols_list in row_trees]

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
                if r2 >= rows:
                    break
                target_row = row_sets[r2]
                if c1 in target_row and c2 in target_row:
                    count += 1
    return count


def solve_part2(text: str) -> int:
    grid = parse_grid(text)
    trees = [
        (r, c)
        for r, row in enumerate(grid)
        for c, ch in enumerate(row)
        if ch == "#"
    ]
    tree_set = set(trees)

    count = 0
    # Sort trees by (r, c); for p0 = (r0, c0) and p1 = (r1, c1) with r1 >= r0 and c1 > c0:
    # a = r1 - r0 >= 0, b = c1 - c0 > 0 uniquely parameterizes every square.
    n = len(trees)
    for i in range(n):
        r0, c0 = trees[i]
        for j in range(i + 1, n):
            r1, c1 = trees[j]
            if c1 <= c0:
                continue
            a = r1 - r0
            b = c1 - c0
            if (r0 + b, c0 - a) in tree_set and (r1 + b, c1 - a) in tree_set:
                count += 1
    return count


def run_tests() -> None:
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
        assert solve_part1(ex) == 1, f"One-square example {idx} failed: {solve_part1(ex)}"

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
        assert solve_part1(ex) == 2, f"Two-square example {idx} failed: {solve_part1(ex)}"

    five_square_example = """
    #.#.#
    .....
    #.#.#
    .....
    #.#.#
    """
    assert solve_part1(five_square_example) == 5

    thirty_square_example = """
    #####
    #####
    #####
    #####
    #####
    """
    assert solve_part1(thirty_square_example) == 30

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
    for idx, ex in enumerate(p2_one_square_examples, 1):
        assert solve_part2(ex) == 1, f"Part 2 one-square example {idx} failed: {solve_part2(ex)}"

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
    for idx, ex in enumerate(p2_six_square_examples, 1):
        assert solve_part2(ex) == 6, f"Part 2 six-square example {idx} failed: {solve_part2(ex)}"

    p2_five_square_example = """
    #.###
    .##.#
    ##.##
    .#.#.
    .##.#
    """
    assert solve_part2(p2_five_square_example) == 5

    p2_196_square_example = """
    #######
    #######
    #######
    #######
    #######
    #######
    #######
    """
    assert solve_part2(p2_196_square_example) == 196


def main() -> None:
    run_tests()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day03" / "puzzle_input.txt"
    puzzle_text = input_path.read_text()
    print(f"Part 1: {solve_part1(puzzle_text)}")
    print(f"Part 2: {solve_part2(puzzle_text)}")


if __name__ == "__main__":
    main()
