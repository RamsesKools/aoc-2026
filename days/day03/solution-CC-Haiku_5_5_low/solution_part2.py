"""Day 3 part 2: count squares at any rotation whose four corners are trees.

Each square is counted once: walk its corners counterclockwise starting from the
corner where the outgoing edge vector v lies in the half-open quadrant
{x > 0, y >= 0}. For that corner p, the other corners are p+v, p+v+rot(v),
p+rot(v) with rot(x, y) = (-y, x).
"""

from pathlib import Path
import sys

INPUT = Path(__file__).resolve().parents[3] / "inputs" / "day03" / "puzzle_input.txt"


def count_squares(grid: list[str]) -> int:
    trees = [(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "#"]
    tree_set = set(trees)
    total = 0
    for pr, pc in trees:
        for qr, qc in trees:
            dr, dc = qr - pr, qc - pc  # v = (dx, dy) = (dc, dr)
            dx, dy = dc, dr
            if not (dx > 0 and dy >= 0):
                continue
            # rot(v) = (-dy, dx)
            rx, ry = -dy, dx
            # corners in (col, row) terms: p, p+v, p+v+rot, p+rot
            # corners as (row, col); a column step is dx, a row step is dy
            c1 = (pr + dy, pc + dx)
            c2 = (pr + dy + ry, pc + dx + rx)
            c3 = (pr + ry, pc + rx)
            if c1 in tree_set and c2 in tree_set and c3 in tree_set:
                total += 1
    return total


def main() -> None:
    lines = [line.rstrip("\n") for line in INPUT.read_text().splitlines() if line.strip()]
    print(count_squares(lines))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        examples = [
            (["#...#", ".....", ".....", ".....", "#...#"], 1),
            ([".#...", "....#", ".....", "#....", "...#."], 1),
            (["..#..", ".....", "#...#", ".....", "..#.."], 1),
            (["....#..", ".......", "#......", ".......", "......#", ".......", "..#...."], 1),
            (["#..#..#", ".......", ".......", "#..#..#", ".......", ".......", "#..#..#"], 6),
            (["..#....", "....#..", ".#....#", "...#...", "#....#.", "..#....", "....#.."], 6),
            (["#.###", ".##.#", "##.##", ".#.#.", ".##.#"], 5),
            (["#######"] * 7, 196),
        ]
        for i, (grid, expected) in enumerate(examples, 1):
            got = count_squares(grid)
            status = "ok" if got == expected else "FAIL"
            print(f"example {i}: got {got}, expected {expected} {status}")
    else:
        main()
