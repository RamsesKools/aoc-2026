from pathlib import Path


INPUT = Path(__file__).resolve().parents[3] / "inputs/day03/puzzle_input.txt"


def count_squares(grid: list[str], *, allow_rotation: bool = False) -> int:
    if not grid or not grid[0]:
        return 0

    rows = [sum(1 << x for x, cell in enumerate(row) if cell == "#") for row in grid]
    total = 0
    for span in range(1, min(len(grid), len(grid[0]))):
        # From the topmost vertex (top-left if aligned), the two sides go
        # (run, drop) and (-drop, run), so the box spans run + drop cells.
        for drop in range(span if allow_rotation else 1):
            run = span - drop
            for top in range(len(rows) - span):
                # Shift each corner's row so its bit marks the box's left edge.
                corners = (
                    (rows[top] >> drop)
                    & (rows[top + drop] >> span)
                    & rows[top + run]
                    & (rows[top + span] >> run)
                )
                total += corners.bit_count()
    return total


def main() -> None:
    grid = INPUT.read_text().splitlines()
    print(f"Part 1: {count_squares(grid)}")
    print(f"Part 2: {count_squares(grid, allow_rotation=True)}")


if __name__ == "__main__":
    main()
