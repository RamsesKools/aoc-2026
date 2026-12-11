import sys
from pathlib import Path

DIRS = {'U': (-1, 0), 'D': (1, 0), 'L': (0, -1), 'R': (0, 1)}
OPP = {'U': 'D', 'D': 'U', 'L': 'R', 'R': 'L'}
SHAPES = {'|': 'UD', '-': 'LR', 'F': 'DR', '7': 'DL', 'L': 'UR', 'J': 'UL'}
COST = {'|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13}


def solve(text):
    grid = [l for l in text.split('\n') if l.strip()]
    H, W = len(grid), len(grid[0])
    cand = {}
    for r in range(H):
        for c in range(W):
            ch = grid[r][c]
            if ch == '#':
                continue
            cand[(r, c)] = set(SHAPES) if ch == '.' else {ch}
    changed = True
    while changed:
        changed = False
        for (r, c), s in cand.items():
            # possible connection values per direction given neighbors
            allowed = {}
            for d, (dr, dc) in DIRS.items():
                n = cand.get((r + dr, c + dc))
                if n is None:
                    allowed[d] = {False}
                else:
                    allowed[d] = {OPP[d] in SHAPES[x] for x in n}
            new = {x for x in s if all((d in SHAPES[x]) in allowed[d] for d in DIRS)}
            if new != s:
                cand[(r, c)] = new
                changed = True
    total = 0
    for (r, c), s in cand.items():
        if len(s) == 1:
            (x,) = s
            total += COST[x] * (1 + r + 1000 * c)
        elif not s:
            raise ValueError('contradiction at', r, c)
    return total


if __name__ == '__main__':
    ex1 = "...#..\n......\nF...F.\nL..7..\n......\n...#..\n"
    ex2 = "F-7\n|#|\nL-J\n"
    ex3 = "..........\n.|.F..|...\n..|....-..\n...L.F-..J\nL...#...-.\n.....-...|\n..7#L..|..\n|.........\n..||..-.-.\n..........\n"
    assert solve(ex1) == 290521, solve(ex1)
    assert solve(ex2) == 50104, solve(ex2)
    assert solve(ex3) == 1853455, solve(ex3)
    p = Path(__file__).resolve().parents[3] / 'inputs/day09/puzzle_input.txt'
    print(solve(p.read_text()))
