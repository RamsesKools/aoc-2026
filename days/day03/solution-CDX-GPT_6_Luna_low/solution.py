from pathlib import Path


def count_squares(rows: list[str]) -> int:
    """Count axis-aligned squares whose four corner cells contain trees."""
    if not rows:
        return 0

    width = len(rows[0])
    if any(len(row) != width for row in rows):
        raise ValueError("map rows must have equal widths")

    trees = [{col for col, cell in enumerate(row) if cell == "#"} for row in rows]
    height = len(rows)
    total = 0

    # Every square has a unique top-left corner and side length.
    for top in range(height):
        for left in trees[top]:
            max_side = min(height - 1 - top, width - 1 - left)
            for side in range(1, max_side + 1):
                right = left + side
                if (
                    right in trees[top]
                    and left in trees[top + side]
                    and right in trees[top + side]
                ):
                    total += 1
    return total


def count_rotated_squares(rows: list[str]) -> int:
    """Count all squares with tree corners, including rotated squares."""
    trees = {
        (row, col)
        for row, line in enumerate(rows)
        for col, cell in enumerate(line)
        if cell == "#"
    }
    points = list(trees)
    diagonal_count = 0

    # The endpoints of either diagonal determine the other two corners.
    # Each square is found twice, once for each diagonal.
    for index, (row1, col1) in enumerate(points):
        for other_index in range(index + 1, len(points)):
            row2, col2 = points[other_index]
            row_sum = row1 + row2
            col_sum = col1 + col2
            row_delta = row2 - row1
            col_delta = col2 - col1

            # The remaining corners must have integer grid coordinates.
            if (row_sum - col_delta) % 2 or (col_sum + row_delta) % 2:
                continue

            corner1 = ((row_sum - col_delta) // 2, (col_sum + row_delta) // 2)
            corner2 = ((row_sum + col_delta) // 2, (col_sum - row_delta) // 2)
            if corner1 in trees and corner2 in trees:
                diagonal_count += 1

    return diagonal_count // 2


def main() -> None:
    input_path = Path(__file__).resolve().parents[3] / "inputs/day03/puzzle_input.txt"
    rows = input_path.read_text().splitlines()
    print(f"Part One: {count_squares(rows)}")
    print(f"Part Two: {count_rotated_squares(rows)}")


if __name__ == "__main__":
    main()
