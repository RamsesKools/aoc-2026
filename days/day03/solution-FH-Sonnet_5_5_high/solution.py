import sys
from pathlib import Path


def count_squares(text: str) -> int:
    grid = [l.strip() for l in text.splitlines() if l.strip()]
    h = len(grid)
    w = max(map(len, grid)) if grid else 0
    # row bitmasks
    rows = [sum(1 << x for x, c in enumerate(r) if c == '#') for r in grid]
    total = 0
    for k in range(1, min(h, w)):
        for y in range(h - k):
            both = rows[y] & (rows[y] >> k) & rows[y + k] & (rows[y + k] >> k)
            total += bin(both).count('1')
    return total


def count_squares_any(text: str) -> int:
    """Squares at any rotation. Each square is counted once via its edge
    vector (a, b) with a >= 1, b >= 0 (one of the 4 rotations of the edge)."""
    grid = [l.strip() for l in text.splitlines() if l.strip()]
    trees = {(x, y) for y, r in enumerate(grid) for x, c in enumerate(r) if c == '#'}
    total = 0
    for (x, y) in trees:
        for (px, py) in trees:
            a, b = px - x, py - y
            if a < 1 or b < 0:
                continue
            # other corners: p + rot90(v) where rot90(a, b) = (-b, a)
            if (x - b, y + a) in trees and (px - b, py + a) in trees:
                total += 1
    return total


EXAMPLES2 = [
    ("#...#\n.....\n.....\n.....\n#...#", 1),
    (".#...\n....#\n.....\n#....\n...#.", 1),
    ("..#..\n.....\n#...#\n.....\n..#..", 1),
    ("....#..\n.......\n#......\n.......\n......#\n.......\n..#....", 1),
    ("#..#..#\n.......\n.......\n#..#..#\n.......\n.......\n#..#..#", 6),
    ("..#....\n....#..\n.#....#\n...#...\n#....#.\n..#....\n....#..", 6),
    ("#.###\n.##.#\n##.##\n.#.#.\n.##.#", 5),
    ("#######\n" * 7, 196),
]

EXAMPLES = [
    ("#...#\n.....\n.....\n.....\n#...#", 1),
    (".#..#\n.....\n.....\n.#..#\n.....", 1),
    (".....\n.....\n.##..\n.##..\n.....", 1),
    ("#.###\n.##.#\n##.##\n.#.#.\n.##.#", 1),
    ("#..#\n.##.\n.##.\n#..#", 2),
    ("#...#..\n.......\n..#...#\n.......\n#...#..\n.......\n..#...#", 2),
    (".##..\n.##.#\n.....\n#.##.\n..##.", 2),
    ("#.#.#\n.....\n#.#.#\n.....\n#.#.#", 5),
    ("#####\n" * 5, 30),
]

if __name__ == "__main__":
    for t, e in EXAMPLES:
        assert count_squares(t) == e, (t, e, count_squares(t))
    for t, e in EXAMPLES2:
        assert count_squares_any(t) == e, (t, e, count_squares_any(t))
    print("examples ok")
    p = Path(__file__).resolve().parents[3] / "inputs/day03/puzzle_input.txt"
    print("Part 1:", count_squares(p.read_text()))
    print("Part 2:", count_squares_any(p.read_text()))
