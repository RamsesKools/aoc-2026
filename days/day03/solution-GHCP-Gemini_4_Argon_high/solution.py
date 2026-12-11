from pathlib import Path


def solve_part1(text: str) -> int:
    lines = [line.strip() for line in text.strip().splitlines() if line.strip()]
    h = len(lines)
    row_trees = [
        [c for c, ch in enumerate(line) if ch == "#"]
        for line in lines
    ]
    row_sets = [set(cols) for cols in row_trees]

    count = 0
    for r, cols in enumerate(row_trees):
        n = len(cols)
        for i in range(n):
            c1 = cols[i]
            for j in range(i + 1, n):
                c2 = cols[j]
                r2 = r + (c2 - c1)
                if r2 < h:
                    target_row = row_sets[r2]
                    if c1 in target_row and c2 in target_row:
                        count += 1
    return count


def solve_part2(text: str) -> int:
    lines = [line.strip() for line in text.strip().splitlines() if line.strip()]
    h = len(lines)
    row_trees = [
        [c for c, ch in enumerate(line) if ch == "#"]
        for line in lines
    ]
    row_sets = [set(cols) for cols in row_trees]

    count = 0
    for r1 in range(h):
        cols1 = row_trees[r1]
        for i, c1 in enumerate(cols1):
            # dr == 0 case (grid-aligned)
            for c2 in cols1[i + 1 :]:
                dc = c2 - c1
                r_next = r1 + dc
                if r_next >= h:
                    break
                target_row = row_sets[r_next]
                if c1 in target_row and c2 in target_row:
                    count += 1

            # dr > 0 case (rotated)
            for r2 in range(r1 + 1, h):
                dr = r2 - r1
                if c1 - dr < 0:
                    break
                c_d = c1 - dr
                for c2 in row_trees[r2]:
                    if c2 <= c1:
                        continue
                    dc = c2 - c1
                    if r2 + dc >= h:
                        break
                    if c_d in row_sets[r1 + dc] and (c2 - dr) in row_sets[r2 + dc]:
                        count += 1
    return count


def test_examples() -> None:
    examples = [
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
    for idx, (grid, expected) in enumerate(examples, 1):
        actual = solve_part1(grid)
        assert actual == expected, f"Part 1 Example {idx} failed: got {actual}, expected {expected}"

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
    for idx, (grid, expected) in enumerate(examples_part2, 1):
        actual = solve_part2(grid)
        assert actual == expected, f"Part 2 Example {idx} failed: got {actual}, expected {expected}"


def main() -> None:
    test_examples()
    input_path = Path("inputs/day03/puzzle_input.txt")
    text = input_path.read_text()
    print(f"Part 1: {solve_part1(text)}")
    print(f"Part 2: {solve_part2(text)}")


if __name__ == "__main__":
    main()
