from pathlib import Path


def count_squares(grid: list[str]) -> int:
    width = len(grid[0])
    rows = [sum(1 << x for x, cell in enumerate(row) if cell == "#") for row in grid]
    total = 0
    for size in range(1, min(len(rows), width)):
        for top in range(len(rows) - size):
            shared = rows[top] & rows[top + size]
            total += (shared & (shared >> size)).bit_count()
    return total


def count_all_squares(grid: list[str]) -> int:
    height, width = len(grid), len(grid[0])
    rows = [sum(1 << x for x, cell in enumerate(row) if cell == "#") for row in grid]
    total = 0
    # From the top corner, the two sides go (a, b) and (-b, a).
    # a > 0 and b >= 0 pick each square exactly once.
    for a in range(1, min(height, width)):
        for b in range(min(height, width) - a):
            for top in range(height - a - b):
                bottom = rows[top + a + b]
                bottom = bottom >> (a - b) if a >= b else bottom << (b - a)
                corners = rows[top] & (rows[top + b] >> a) & (rows[top + a] << b) & bottom
                total += corners.bit_count()
    return total


def main() -> None:
    grid = Path("inputs/day03/puzzle_input.txt").read_text().splitlines()
    print("Part 1:", count_squares(grid))
    print("Part 2:", count_all_squares(grid))


if __name__ == "__main__":
    main()
