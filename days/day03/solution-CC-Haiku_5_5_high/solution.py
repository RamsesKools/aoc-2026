"""Day 3: Foggy Forest.

Part 1: count axis-aligned squares (any size >= 1) whose four corners are all trees.
Part 2: count squares at any rotation whose four corners are all trees.
"""

from pathlib import Path

INPUT_PATH = Path(__file__).resolve().parents[3] / "inputs" / "day03" / "puzzle_input.txt"


def count_squares(grid: list[str]) -> int:
    """Part 1: grid-aligned squares only."""
    height = len(grid)
    width = len(grid[0]) if height else 0
    count = 0
    for r in range(height):
        row = grid[r]
        for c in range(width):
            if row[c] != "#":
                continue
            # (r, c) is the top-left corner; try every side length d.
            max_d = min(height - r, width - c)
            for d in range(1, max_d):
                if (
                    row[c + d] == "#"
                    and grid[r + d][c] == "#"
                    and grid[r + d][c + d] == "#"
                ):
                    count += 1
    return count


def count_rotated_squares(grid: list[str]) -> int:
    """Part 2: squares at any rotation.

    Take an ordered pair of trees p -> q as one edge, with v = q - p.
    The square on the left of that edge has corners p, q, q + R(v), p + R(v),
    where R(x, y) = (-y, x) is a 90 degree counter-clockwise rotation.
    Every square has four counter-clockwise edges, and each one finds the same
    square, so the total is divided by 4.
    """
    trees = [(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "#"]
    tree_set = set(trees)
    hits = 0
    for pr, pc in trees:
        for qr, qc in trees:
            if (pr, pc) == (qr, qc):
                continue
            vr, vc = qr - pr, qc - pc
            # R(v) = (-vc, vr)
            off_r, off_c = -vc, vr
            if (pr + off_r, pc + off_c) in tree_set and (qr + off_r, qc + off_c) in tree_set:
                hits += 1
    assert hits % 4 == 0, f"hit count {hits} is not divisible by 4"
    return hits // 4


EXAMPLES_PART1 = [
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

EXAMPLES_PART2 = [
    ("#...#\n.....\n.....\n.....\n#...#", 1),
    (".#...\n....#\n.....\n#....\n...#.", 1),
    ("..#..\n.....\n#...#\n.....\n..#..", 1),
    ("....#..\n.......\n#......\n.......\n......#\n.......\n..#....", 1),
    ("#..#..#\n.......\n.......\n#..#..#\n.......\n.......\n#..#..#", 6),
    ("..#....\n....#..\n.#....#\n...#...\n#....#.\n..#....\n....#..", 6),
    ("#.###\n.##.#\n##.##\n.#.#.\n.##.#", 5),
    ("#######\n#######\n#######\n#######\n#######\n#######\n#######", 196),
]


def main() -> None:
    for grid, expected in EXAMPLES_PART1:
        got = count_squares(grid)
        assert got == expected, f"part 1 example expected {expected}, got {got}"

    for text, expected in EXAMPLES_PART2:
        got = count_rotated_squares(text.splitlines())
        assert got == expected, f"part 2 example expected {expected}, got {got}"

    grid = [line.rstrip("\n") for line in INPUT_PATH.read_text().splitlines() if line.strip()]
    print(f"part 1: {count_squares(grid)}")
    print(f"part 2: {count_rotated_squares(grid)}")


if __name__ == "__main__":
    main()
