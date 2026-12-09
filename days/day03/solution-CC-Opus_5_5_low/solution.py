import sys


def count(text):
    g = [l for l in text.strip().splitlines()]
    H = len(g)
    rows = [[c for c, ch in enumerate(l) if ch == "#"] for l in g]
    n = 0
    for r, cs in enumerate(rows):
        for i, a in enumerate(cs):
            for b in cs[i + 1:]:
                r2 = r + b - a
                if r2 < H and g[r2][a] == "#" and g[r2][b] == "#":
                    n += 1
    return n


TESTS = [("#...#\n.....\n.....\n.....\n#...#", 1), ("#.###\n.##.#\n##.##\n.#.#.\n.##.#", 1),
         ("#...#..\n.......\n..#...#\n.......\n#...#..\n.......\n..#...#", 2),
         (".##..\n.##.#\n.....\n#.##.\n..##.", 2), ("#.#.#\n.....\n#.#.#\n.....\n#.#.#", 5),
         ("#####\n" * 5, 30)]
for t, e in TESTS:
    assert count(t) == e, (t, count(t), e)
path = sys.argv[1] if len(sys.argv) > 1 else "inputs/day03/puzzle_input.txt"
print(count(open(path).read()))
