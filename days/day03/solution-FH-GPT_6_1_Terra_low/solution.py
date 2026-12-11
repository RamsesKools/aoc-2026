from pathlib import Path


def count_squares(grid: list[str]) -> int:
    rows = [sum(1 << x for x, cell in enumerate(row) if cell == '#') for row in grid]
    height, width = len(rows), len(grid[0])
    total = 0
    for side in range(1, min(height, width)):
        for y in range(height - side):
            corners = rows[y] & rows[y + side]
            total += (corners & (corners >> side)).bit_count()
    return total


def count_all_squares(grid: list[str]) -> int:
    rows = [sum(1 << x for x, cell in enumerate(row) if cell == '#') for row in grid]
    height, width = len(rows), len(grid[0])
    total = 0
    # From the unique top corner, move (a, b) to the right corner and
    # (-b, a) to the left corner.  a > 0 and b >= 0 avoid duplicates.
    for a in range(1, min(height, width)):
        for b in range(min(height, width) - a):
            for y in range(height - a - b):
                bottom = rows[y + a + b]
                delta = a - b
                bottom = bottom >> delta if delta >= 0 else bottom << -delta
                total += (rows[y] & (rows[y + b] >> a) &
                          (rows[y + a] << b) & bottom).bit_count()
    return total


def main() -> None:
    path = Path(__file__).resolve().parents[3] / 'inputs/day03/puzzle_input.txt'
    grid = path.read_text().splitlines()
    print(f"Part 1: {count_squares(grid)}")
    print(f"Part 2: {count_all_squares(grid)}")


if __name__ == '__main__':
    main()
