"""Day 3 part 1: count axis-aligned squares whose four corners are trees."""

from pathlib import Path
import sys

INPUT = Path(__file__).resolve().parents[3] / "inputs" / "day03" / "puzzle_input.txt"


def count_squares(grid: list[str]) -> int:
    rows = len(grid)
    total = 0
    for r1 in range(rows):
        for r2 in range(r1 + 1, rows):
            side = r2 - r1
            width = min(len(grid[r1]), len(grid[r2]))
            for c in range(width - side):
                if (
                    grid[r1][c] == "#"
                    and grid[r1][c + side] == "#"
                    and grid[r2][c] == "#"
                    and grid[r2][c + side] == "#"
                ):
                    total += 1
    return total


def main() -> None:
    lines = [line.rstrip("\n") for line in INPUT.read_text().splitlines() if line.strip()]
    print(count_squares(lines))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        examples = [
            (["#...#", ".....", ".....", ".....", "#...#"], 1),
            ([".#..#", ".....", ".....", ".#..#", "....."], 1),
            ([".....", ".....", ".##..", ".##..", "....."], 1),
            (["#.###", ".##.#", "##.##", ".#.#.", ".##.#"], 1),
            (["#..#", ".##.", ".##.", "#..#"], 2),
            (["#...#", ".....", "..#.#", ".....", "#.#.#"], 2),
            (["#...#..", ".......", "..#...#", ".......", "#...#..", ".......", "..#...#"], 2),
            ([".##..", ".##.#", ".....", "#.##.", "..##."], 2),
            (["#.#.#", ".....", "#.#.#", ".....", "#.#.#"], 5),
            (["#####"] * 5, 30),
        ]
        for i, (grid, expected) in enumerate(examples, 1):
            got = count_squares(grid)
            status = "ok" if got == expected else "FAIL"
            print(f"example {i}: got {got}, expected {expected} {status}")
    else:
        main()
