from pathlib import Path
import sys

INPUT = Path(__file__).resolve().parents[3] / "inputs" / "day03" / "puzzle_input.txt"


def count_axis_squares(lines):
    grid = [line.rstrip("\n") for line in lines if line.strip()]
    rows = len(grid)
    total = 0
    for r in range(rows):
        cols = len(grid[r])
        for c in range(cols):
            if grid[r][c] != "#":
                continue
            for d in range(1, max(rows, cols)):
                r2, c2 = r + d, c + d
                if r2 >= rows or c2 >= len(grid[r]):
                    break
                if (
                    c2 < len(grid[r2])
                    and grid[r][c2] == "#"
                    and grid[r2][c] == "#"
                    and grid[r2][c2] == "#"
                ):
                    total += 1
    return total


def count_rotated_squares(lines):
    """Count all squares (any rotation) whose four corners are trees.

    Each square has four directed edges going counterclockwise. For a directed
    edge A->B with vector v = B - A, the other corners are B + rot(v) and
    A + rot(v), where rot(dx, dy) = (-dy, dx). Each square is found once per
    edge, so the total is divided by 4.
    """
    grid = [line.rstrip("\n") for line in lines if line.strip()]
    trees = [
        (r, c)
        for r, row in enumerate(grid)
        for c, ch in enumerate(row)
        if ch == "#"
    ]
    tree_set = set(trees)
    hits = 0
    for ar, ac in trees:
        for br, bc in trees:
            if ar == br and ac == bc:
                continue
            dr, dc = br - ar, bc - ac
            # rot(v) = (-dc, dr) in (col, row) terms; use (row, col) consistently
            pr, pc = -dc, dr
            cr, cc = br + pr, bc + pc
            dr_, dc_ = ar + pr, ac + pc
            if (cr, cc) in tree_set and (dr_, dc_) in tree_set:
                hits += 1
    return hits // 4


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else INPUT
    with open(path) as f:
        lines = f.readlines()
    print(count_axis_squares(lines))
    print(count_rotated_squares(lines))


if __name__ == "__main__":
    main()
