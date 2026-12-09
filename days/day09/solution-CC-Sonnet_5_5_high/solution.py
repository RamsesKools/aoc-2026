import sys
from pathlib import Path

# directions: 0=up, 1=down, 2=left, 3=right
DELTA = [(-1, 0), (1, 0), (0, -1), (0, 1)]
OPP = [1, 0, 3, 2]
SHAPES = {
    "|": {0, 1},
    "-": {2, 3},
    "F": {1, 3},
    "7": {1, 2},
    "L": {0, 3},
    "J": {0, 2},
}
COST = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


def deduce(grid):
    h, w = len(grid), len(grid[0])
    poss = {}
    for r in range(h):
        for c in range(w):
            ch = grid[r][c]
            if ch == "#":
                continue
            poss[(r, c)] = set(SHAPES) if ch == "." else {ch}

    def can_connect(pos, d):
        return any(d in SHAPES[s] for s in poss[pos])

    def can_not_connect(pos, d):
        return any(d not in SHAPES[s] for s in poss[pos])

    changed = True
    while changed:
        changed = False
        for (r, c), ps in poss.items():
            keep = set()
            for s in ps:
                ok = True
                for d in range(4):
                    nb = (r + DELTA[d][0], c + DELTA[d][1])
                    exists = nb in poss
                    if d in SHAPES[s]:
                        if not (exists and can_connect(nb, OPP[d])):
                            ok = False
                            break
                    elif exists and not can_not_connect(nb, OPP[d]):
                        ok = False
                        break
                if ok:
                    keep.add(s)
            if keep != ps:
                poss[(r, c)] = keep
                changed = True
    return poss


def solve(text):
    grid = [l for l in text.split("\n") if l.strip()]
    poss = deduce(grid)
    total = 0
    for (r, c), ps in poss.items():
        if len(ps) == 1:
            (s,) = ps
            total += COST[s] * (1 + r + 1000 * c)
    return total


EXAMPLES = [
    ("...#..\n......\nF...F.\nL..7..\n......\n...#..", 290521),
    ("F-7\n|#|\nL-J", 50104),
    (
        "..........\n.|.F..|...\n..|....-..\n...L.F-..J\nL...#...-.\n.....-...|\n"
        "..7#L..|..\n|.........\n..||..-.-.\n..........",
        1853455,
    ),
]

if __name__ == "__main__":
    for text, want in EXAMPLES:
        got = solve(text)
        print("example", got, want, "OK" if got == want else "FAIL")
    root = Path(__file__).resolve().parents[3]
    print("part1:", solve((root / "inputs/day09/puzzle_input.txt").read_text()))
