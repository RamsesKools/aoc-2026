import sys
from pathlib import Path

DIRS = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}
OPP = {"U": "D", "D": "U", "L": "R", "R": "L"}
SHAPES = {
    "|": {"U", "D"},
    "-": {"L", "R"},
    "F": {"D", "R"},
    "7": {"D", "L"},
    "L": {"U", "R"},
    "J": {"U", "L"},
}
COST = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
SHAPE_OF = {frozenset(v): k for k, v in SHAPES.items()}


def solve(text: str) -> int:
    grid = [list(line) for line in text.splitlines() if line.strip()]
    h = len(grid)
    w = len(grid[0])
    grid_out = [row[:] for row in grid]

    def inb(r, c):
        return 0 <= r < h and 0 <= c < w

    changed = True
    while changed:
        changed = False
        for r in range(h):
            for c in range(w):
                if grid_out[r][c] != ".":
                    continue
                possible = set()
                forced = set()
                for d, (dr, dc) in DIRS.items():
                    nr, nc = r + dr, c + dc
                    if not inb(nr, nc):
                        continue
                    t = grid_out[nr][nc]
                    if t == "#":
                        continue
                    if t == ".":
                        possible.add(d)
                    elif OPP[d] in SHAPES[t]:
                        possible.add(d)
                        forced.add(d)
                    # known tile not connecting back -> impossible
                if len(possible) == 2:
                    grid_out[r][c] = SHAPE_OF[frozenset(possible)]
                    changed = True
                elif len(forced) == 2:
                    grid_out[r][c] = SHAPE_OF[frozenset(forced)]
                    changed = True

    total = 0
    for r in range(h):
        for c in range(w):
            t = grid_out[r][c]
            if t in COST:
                total += COST[t] * (1 + r + 1000 * c)
    return total


EXAMPLE1 = """\
F-7#F7
L.....
F..JF.
L..7..
F.....
L-J#LJ
"""

if __name__ == "__main__":
    # sanity checks from the puzzle text
    ex_small = "F-7\n|#|\nL-J\n"
    assert solve(ex_small) == 50104, solve(ex_small)
    ex_big = """\
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
"""
    assert solve(ex_big) == 1853455, solve(ex_big)
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / "../../inputs/day09/puzzle_input.txt"
    print(solve(path.read_text()))
