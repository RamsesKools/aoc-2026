"""Day 9: Peaceful Parlor - deduce soft-serve mainboard traces."""
from pathlib import Path

DIRS = {"u": (-1, 0), "d": (1, 0), "l": (0, -1), "r": (0, 1)}
PIECES = {"|": "ud", "-": "lr", "F": "dr", "7": "dl", "L": "ur", "J": "ul"}
OPP = {"u": "d", "d": "u", "l": "r", "r": "l"}
BASE = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


def read_grid(path):
    return [line.rstrip("\n") for line in Path(path).read_text().splitlines() if line.strip()]


def deduce(rows):
    """Fill damaged tiles that must be a single shape; return grid of chars."""
    grid = [list(row) for row in rows]
    height, width = len(grid), len(grid[0])

    def neighbour(r, c, d):
        dr, dc = DIRS[d]
        rr, cc = r + dr, c + dc
        return (rr, cc) if 0 <= rr < height and 0 <= cc < width else None

    progress = True
    while progress:
        progress = False
        for r in range(height):
            for c in range(width):
                if grid[r][c] != ".":
                    continue
                open_dirs, must_dirs = [], set()
                for d in DIRS:
                    spot = neighbour(r, c, d)
                    if spot is None:
                        continue          # board edge: nothing there
                    rr, cc = spot
                    char = grid[rr][cc]
                    if char == "#":
                        continue          # obstruction
                    if char == ".":
                        open_dirs.append(d)
                    elif OPP[d] in PIECES[char]:
                        must_dirs.add(d)  # trace reaches back to us
                if len(set(open_dirs + list(must_dirs))) < 2:
                    continue              # cannot connect to two neighbours
                shapes = [p for p, ds in PIECES.items()
                          if set(ds) <= set(open_dirs) | must_dirs and must_dirs <= set(ds)]
                if len(set(shapes)) == 1:
                    grid[r][c] = shapes[0]
                    progress = True
    return grid


def print_time(grid):
    total = 0
    for r, row in enumerate(grid):
        for c, char in enumerate(row):
            if char in BASE:
                total += BASE[char] * (1 + r + 1000 * c)
    return total


def main():
    # Run from anywhere: the input lives in the repo, next to days/.
    input_path = Path(__file__).resolve().parents[3] / "inputs/day09/puzzle_input.txt"
    grid = deduce(read_grid(input_path))
    print("\n".join("".join(row) for row in grid))
    print("print time:", print_time(grid))


if __name__ == "__main__":
    main()
