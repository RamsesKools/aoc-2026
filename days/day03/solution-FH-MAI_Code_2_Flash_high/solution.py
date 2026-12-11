from itertools import combinations
from pathlib import Path


def count_squares(grid: list[str]) -> int:
    """Count squares of any rotation whose four corners are trees."""
    height = len(grid)
    width = len(grid[0]) if grid else 0
    trees = {
        (row, column)
        for row in range(height)
        for column in range(width)
        if grid[row][column] == '#'
    }

    squares = set()
    for first, second in combinations(sorted(trees), 2):
        row_delta = second[0] - first[0]
        column_delta = second[1] - first[1]

        # The two possible perpendicular translations complete a square.
        for perpendicular_row, perpendicular_column in (
            (-column_delta, row_delta),
            (column_delta, -row_delta),
        ):
            third = (
                first[0] + perpendicular_row,
                first[1] + perpendicular_column,
            )
            fourth = (
                second[0] + perpendicular_row,
                second[1] + perpendicular_column,
            )
            if third in trees and fourth in trees:
                squares.add(tuple(sorted((first, second, third, fourth))))

    return len(squares)


PART_TWO_EXAMPLES = {
    "#...#\n.....\n.....\n.....\n#...#": 1,
    ".#...\n....#\n.....\n#....\n...#.": 1,
    "..#..\n.....\n#...#\n.....\n..#..": 1,
    "....#..\n.......\n#......\n.......\n......#\n.......\n..#....": 1,
    "#..#..#\n.......\n.......\n#..#..#\n.......\n.......\n#..#..#": 6,
    "..#....\n....#..\n.#....#\n...#...\n#....#.\n..#....\n....#..": 6,
    "#.###\n.##.#\n##.##\n.#.#.\n.##.#": 5,
    "#######\n#######\n#######\n#######\n#######\n#######\n#######": 196,
}


def main() -> None:
    for puzzle, expected in PART_TWO_EXAMPLES.items():
        actual = count_squares(puzzle.splitlines())
        if actual != expected:
            raise AssertionError(f"Part Two example failed: got {actual}, expected {expected}")

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day03" / "puzzle_input.txt"
    grid = input_path.read_text().strip().splitlines()
    print(count_squares(grid))


if __name__ == "__main__":
    main()
