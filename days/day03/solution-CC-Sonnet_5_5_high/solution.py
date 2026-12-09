"""Day 3: Foggy Forest - count squares whose four corners are trees."""
import sys
from pathlib import Path

EXAMPLES = [
    (1, "#...#\n.....\n.....\n.....\n#...#"),
    (1, ".#..#\n.....\n.....\n.#..#\n....."),
    (1, ".....\n.....\n.##..\n.##..\n....."),
    (1, "#.###\n.##.#\n##.##\n.#.#.\n.##.#"),
    (2, "#..#\n.##.\n.##.\n#..#"),
    (2, "#...#\n.....\n..#.#\n.....\n#.#.#"),
    (2, "#...#..\n.......\n..#...#\n.......\n#...#..\n.......\n..#...#"),
    (2, ".##..\n.##.#\n.....\n#.##.\n..##."),
    (5, "#.#.#\n.....\n#.#.#\n.....\n#.#.#"),
    (30, "#####\n#####\n#####\n#####\n#####"),
]


def count_squares(text: str) -> int:
    rows = [line.strip() for line in text.splitlines() if line.strip()]
    # Each row as a bitmask (bit x set if tree at column x).
    masks = [sum(1 << x for x, c in enumerate(r) if c == "#") for r in rows]
    n = len(masks)
    total = 0
    for d in range(1, n):
        for y in range(n - d):
            # Columns x where (x, y) and (x+d, y) are both trees...
            top = masks[y] & (masks[y] >> d)
            bottom = masks[y + d] & (masks[y + d] >> d)
            total += (top & bottom).bit_count()
    return total


EXAMPLES2 = [
    (1, "#...#\n.....\n.....\n.....\n#...#"),
    (1, ".#...\n....#\n.....\n#....\n...#."),
    (1, "..#..\n.....\n#...#\n.....\n..#.."),
    (1, "....#..\n.......\n#......\n.......\n......#\n.......\n..#...."),
    (6, "#..#..#\n.......\n.......\n#..#..#\n.......\n.......\n#..#..#"),
    (6, "..#....\n....#..\n.#....#\n...#...\n#....#.\n..#....\n....#.."),
    (5, "#.###\n.##.#\n##.##\n.#.#.\n.##.#"),
    (196, "\n".join(["#######"] * 7)),
]


def count_all_squares(text: str) -> int:
    """Count squares at any rotation.

    A square is fixed by its corner p and edge vector (a, b) with a > 0, b >= 0
    (the four rotations of the vector give the same square, so this picks one).
    Corners: p, p+(a,b), p+(a-b,a+b), p+(-b,a).
    The grid is a big int with row stride W and n columns of zero padding on
    both sides, so every offset is a plain right shift and never wraps into
    real cells.
    """
    rows = [line.strip() for line in text.splitlines() if line.strip()]
    n = max(len(r) for r in rows)
    w = 3 * n
    g = 0
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c == "#":
                g |= 1 << (y * w + x + n)
    total = 0
    for a in range(1, n):
        for b in range(0, n):
            if a + b > len(rows) - 1 and a + b > n - 1:
                break
            s1 = b * w + a
            s2 = (a + b) * w + (a - b)
            s3 = a * w - b
            total += (g & (g >> s1) & (g >> s2) & (g >> s3)).bit_count()
    return total


def main() -> None:
    for expected, grid in EXAMPLES:
        got = count_squares(grid)
        assert got == expected, (grid, expected, got)
    for expected, grid in EXAMPLES2:
        got = count_all_squares(grid)
        assert got == expected, (grid, expected, got)
    print("examples ok")
    text = (Path(__file__).resolve().parents[3] / "inputs" / "day03" / "puzzle_input.txt").read_text()
    print("Part 1:", count_squares(text))
    print("Part 2:", count_all_squares(text))


if __name__ == "__main__":
    main()
