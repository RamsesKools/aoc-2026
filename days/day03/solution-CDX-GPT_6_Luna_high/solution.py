from pathlib import Path
import sys


def count_squares(rows: list[str]) -> int:
    if not rows:
        return 0

    width = len(rows[0])
    if any(len(row) != width for row in rows):
        raise ValueError("The map must be rectangular")
    if any(cell not in ".#" for row in rows for cell in row):
        raise ValueError("The map may contain only '.' and '#'")

    trees = {
        (row, column)
        for row, line in enumerate(rows)
        for column, cell in enumerate(line)
        if cell == "#"
    }

    # Every square is found once for each of its four sides. Given one side,
    # its other two corners are displaced by a 90-degree rotation of that side.
    occurrences = 0
    tree_list = list(trees)
    for index, (row1, column1) in enumerate(tree_list):
        for row2, column2 in tree_list[index + 1 :]:
            row_delta = row2 - row1
            column_delta = column2 - column1
            perpendicular = (-column_delta, row_delta)

            for direction in (-1, 1):
                offset_row = direction * perpendicular[0]
                offset_column = direction * perpendicular[1]
                if (
                    (row1 + offset_row, column1 + offset_column) in trees
                    and (row2 + offset_row, column2 + offset_column) in trees
                ):
                    occurrences += 1

    return occurrences // 4


def main() -> None:
    root = Path(__file__).resolve().parents[3]
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else root / "inputs/day03/puzzle_input.txt"
    rows = input_path.read_text().splitlines()
    print(count_squares(rows))


if __name__ == "__main__":
    main()
