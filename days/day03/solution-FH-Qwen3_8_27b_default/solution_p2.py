from pathlib import Path


def count_squares_rotated(rows):
    """Count all squares (any rotation) whose four corners are trees.

    For each pair of trees treated as a side of a square, the other two
    corners are obtained by the perpendicular vector. Each square is then
    counted once per side (4 times), so we divide the total by 4.
    """
    trees = set()
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch == '#':
                trees.add((r, c))
    pts = sorted(trees)
    total = 0
    n = len(pts)
    for i in range(n):
        r, c = pts[i]
        for j in range(i + 1, n):
            r2, c2 = pts[j]
            dr = r2 - r
            dc = c2 - c
            # perpendicular vectors (two orientations)
            for (pr, pc) in ((-dc, dr), (dc, -dr)):
                if (r + pr, c + pc) in trees and (r2 + pr, c2 + pc) in trees:
                    total += 1
    return total // 4


def parse(text):
    return [line.rstrip("\n") for line in text.strip().split("\n")]


EXAMPLES = [
    ("#...#\n.....\n.....\n.....\n#...#", 1),
    (".#...\n....#\n.....\n#....\n...#.", 1),
    ("..#..\n.....\n#...#\n.....\n..#..", 1),
    ("....#..\n.......\n#......\n.......\n......#\n.......\n..#....", 1),
    ("#..#..#\n.......\n.......\n#..#..#\n.......\n.......\n#..#..#", 6),
    ("..#....\n....#..\n.#....#\n...#...\n#....#.\n..#....\n....#..", 6),
    ("#.###\n.##.#\n##.##\n.#.#.\n.##.#", 5),
    ("#######\n#######\n#######\n#######\n#######\n#######\n#######", 196),
]


def main():
    for i, (text, expected) in enumerate(EXAMPLES, 1):
        got = count_squares_rotated(parse(text))
        print(f"example {i}: got {got}, expected {expected} -> {'OK' if got == expected else 'FAIL'}")
        assert got == expected, f"example {i} failed"
    print("all examples passed")
    data = Path("inputs/day03/puzzle_input.txt").read_text()
    print(count_squares_rotated(parse(data)))


if __name__ == "__main__":
    main()
