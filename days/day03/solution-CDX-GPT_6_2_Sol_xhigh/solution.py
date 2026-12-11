from itertools import combinations
from pathlib import Path


def count_aligned_squares(grid: list[str]) -> int:
    if not grid:
        return 0

    row_masks = [
        sum(1 << x for x, cell in enumerate(row) if cell == "#")
        for row in grid
    ]
    total = 0
    for side in range(1, min(len(grid), len(grid[0]))):
        for upper, lower in zip(row_masks, row_masks[side:]):
            # A column is shared if it has a tree in both rows.
            # Two shared columns a side length apart form one square.
            shared = upper & lower
            total += (shared & (shared >> side)).bit_count()
    return total


def count_all_squares(grid: list[str]) -> int:
    trees = {
        (x, y)
        for y, row in enumerate(grid)
        for x, cell in enumerate(row)
        if cell == "#"
    }
    total = 0
    # Start at the topmost corner (leftmost in a tie) and take the edge to its right.
    for (x, y), (right_x, right_y) in combinations(sorted(trees), 2):
        dx, dy = right_x - x, right_y - y
        if dx == 0 or dy < 0:
            continue
        # Rotating this edge by 90 degrees gives the offset to the other two corners.
        if (x - dy, y + dx) in trees and (right_x - dy, right_y + dx) in trees:
            total += 1
    return total


def main() -> None:
    root = Path(__file__).resolve().parents[3]
    grid = (root / "inputs/day03/puzzle_input.txt").read_text().splitlines()
    print(f"Part 1: {count_aligned_squares(grid)}")
    print(f"Part 2: {count_all_squares(grid)}")


if __name__ == "__main__":
    main()
