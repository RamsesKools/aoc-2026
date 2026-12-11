import sys
from pathlib import Path


def count_squares(grid: list[str]) -> int:
    rows = len(grid)
    cols = max((len(r) for r in grid), default=0)
    g = [r.ljust(cols, ".") for r in grid]
    total = 0
    for r in range(rows):
        for c in range(cols):
            if g[r][c] != "#":
                continue
            for d in range(1, max(rows, cols)):
                if r + d >= rows or c + d >= cols:
                    break
                if (g[r][c + d] == "#" and g[r + d][c] == "#"
                        and g[r + d][c + d] == "#"):
                    total += 1
    return total


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3] / "inputs" / "day03" / "puzzle_input.txt"
    grid = [line.rstrip("\n") for line in path.read_text().splitlines() if line.strip()]
    print(count_squares(grid))


if __name__ == "__main__":
    main()
