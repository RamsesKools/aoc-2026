import sys
from pathlib import Path

# directions: U, D, L, R
SHAPES = {"|": "UD", "-": "LR", "F": "DR", "7": "DL", "L": "UR", "J": "UL"}
COST = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
DELTA = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}
OPP = {"U": "D", "D": "U", "L": "R", "R": "L"}


def solve(text):
    g = [l for l in text.splitlines() if l.strip()]
    H, W = len(g), len(g[0])
    dom = {}
    for r in range(H):
        for c in range(W):
            ch = g[r][c]
            if ch == "#":
                continue
            dom[(r, c)] = set(SHAPES) if ch == "." else {ch}

    def can(cell, d, val):
        # can cell have connection status val in direction d?
        if cell not in dom:
            return not val
        return any((d in SHAPES[s]) == val for s in dom[cell])

    changed = True
    while changed:
        changed = False
        for (r, c), ds in dom.items():
            keep = set()
            for s in ds:
                ok = True
                for d, (dr, dc) in DELTA.items():
                    want = d in SHAPES[s]
                    if not can((r + dr, c + dc), OPP[d], want):
                        ok = False
                        break
                if ok:
                    keep.add(s)
            if keep != ds:
                assert keep, (r, c)
                dom[(r, c)] = keep
                changed = True
    total = 0
    for (r, c), ds in dom.items():
        if len(ds) == 1:
            total += COST[next(iter(ds))] * (1 + r + 1000 * c)
    return total


if __name__ == "__main__":
    ex = [("...#..\n......\nF...F.\nL..7..\n......\n...#..", 290521),
          ("F-7\n|#|\nL-J", 50104),
          ("..........\n.|.F..|...\n..|....-..\n...L.F-..J\nL...#...-.\n.....-...|\n..7#L..|..\n|.........\n..||..-.-.\n..........", 1853455)]
    for t, e in ex:
        print(solve(t), e)
    p = sys.argv[1] if len(sys.argv) > 1 else "inputs/day09/puzzle_input.txt"
    print(solve(Path(p).read_text()))
