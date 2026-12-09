import sys


def count(text):
    g = text.strip().splitlines()
    pts = [(r, c) for r, l in enumerate(g) for c, ch in enumerate(l) if ch == "#"]
    s = set(pts)
    n = 0
    for (r, c) in pts:
        for (r2, c2) in pts:
            dc, dr = c2 - c, r2 - r
            if dc > 0 and dr >= 0:
                # w = rotate (dr,dc) by 90: (dc, -dr) in (row, col)
                if (r + dc, c - dr) in s and (r2 + dc, c2 - dr) in s:
                    n += 1
    return n


T = [(".#...\n....#\n.....\n#....\n...#.", 1), ("....#..\n.......\n#......\n.......\n......#\n.......\n..#....", 1),
     ("#..#..#\n.......\n.......\n#..#..#\n.......\n.......\n#..#..#", 6),
     ("..#....\n....#..\n.#....#\n...#...\n#....#.\n..#....\n....#..", 6),
     ("#.###\n.##.#\n##.##\n.#.#.\n.##.#", 5), ("#######\n" * 7, 196)]
for t, e in T:
    assert count(t) == e, (t, count(t), e)
print(count(open(sys.argv[1] if len(sys.argv) > 1 else "inputs/day03/puzzle_input.txt").read()))
