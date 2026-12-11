from pathlib import Path


def count_squares(grid: str) -> int:
    rows = [int(row.replace('.', '0').replace('#', '1'), 2)
            for row in grid.splitlines()]
    total = 0
    for bottom, lower in enumerate(rows):
        for top in range(bottom):
            # Both corner columns must have trees in both rows.
            shared = lower & rows[top]
            total += (shared & (shared >> (bottom - top))).bit_count()
    return total


def count_all_squares(grid: str) -> int:
    trees = {(x, y) for y, row in enumerate(grid.splitlines())
             for x, cell in enumerate(row) if cell == '#'}
    ordered = sorted(trees, key=lambda point: point[::-1])
    total = 0
    for i, (x, y) in enumerate(ordered):
        # From the topmost (then leftmost) corner, exactly one side
        # points right. The other side is its clockwise rotation.
        for j in range(i + 1, len(ordered)):
            right_x, right_y = ordered[j]
            dx, dy = right_x - x, right_y - y
            if dx > 0 and (x - dy, y + dx) in trees:
                total += (right_x - dy, right_y + dx) in trees
    return total


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[3]
    puzzle = root / 'inputs/day03/puzzle_input.txt'
    grid = puzzle.read_text()
    print(count_squares(grid))
    print(count_all_squares(grid))
