"""Reconstruct the puzzle examples to validate my understanding."""
import re
from collections import deque

def parse_rooms(text):
    rooms = {}
    lines = text.split('\n')
    i = 0
    while i < len(lines):
        m = re.match(r'^Room "(.)":$', lines[i])
        if m:
            cur = m.group(1); i += 1
            while i < len(lines) and not lines[i].strip(): i += 1
            gl = []
            while i < len(lines) and lines[i].strip():
                gl.append(lines[i]); i += 1
            while i < len(lines) and not lines[i].strip(): i += 1
            ml = []
            while i < len(lines) and lines[i].strip():
                ml.append(lines[i]); i += 1
            rooms[cur] = {'g': gl, 'm': ml}
        else:
            i += 1
    return rooms

# ---- Example rooms from part1.md (hand-checked) ----
EX = {
 'T': {'g': ["92tt9","2929t","TTt2T","ttt29","99t9t"],
       'm': ["##.##","##..#","..#..","#...#","##.##"]},
 't': {'g': ["t9tt9","9t2tt","t9t9t","tt22t","9tt29"],
       'm': ["##.##","##..#","..#..","#..##","##.##"]},
 '9': {'g': ["92229","ttt9t","t2ttt","t9t29","9tt9t"],
       'm': ["##.##","###.#","..#..","#.###","##.##"]},
 '2': {'g': ["92299","222t2","222t2","9t222","29229"],
       'm': ["##.##","#..##","..#..","##..#","##.##"]},
}

def expand_once(grid, rooms):
    """Replace each room name with a copy of that room in recursive mode."""
    out = []
    for row in grid:
        pieces = [rooms[ch]['g'] for ch in row]
        for r in range(len(pieces[0])):
            out.append(''.join(p[r] for p in pieces))
    return out

def expand(grid, rooms, n):
    for _ in range(n):
        grid = expand_once(grid, rooms)
    return grid

def render(grid, rooms, verbose=True):
    """Deploy every room in mundane mode."""
    out = []
    for row in grid:
        tiles = [rooms[ch]['m'] for ch in row]
        h = len(tiles[0])
        for r in range(h):
            out.append(''.join(t[r] for t in tiles))
    return out

def bfs_map(grid):
    H = len(grid); W = len(grid[0])
    dist = [[-1]*W for _ in range(H)]
    dq = deque()
    for y in range(H):
        if grid[y][0] == '.':
            dist[y][0] = 0; dq.append((y,0))
    best = None
    while dq:
        y,x = dq.popleft()
        d = dist[y][x]
        if x == W-1 and grid[y][x] == '.':
            best = d
        for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
            ny,nx = y+dy,x+dx
            if 0<=ny<H and 0<=nx<W and grid[ny][nx]=='.' and dist[ny][nx]<0:
                dist[ny][nx] = d+1; dq.append((ny,nx))
    return best

if __name__ == '__main__':
    g = EX['T']['g']
    print("initial map:"); print('\n'.join(g))
    g1 = expand(g, EX, 1)
    print("\nafter 1 expansion:"); print('\n'.join(g1))
    full = render(g1, EX)
    print("\n1-expansion mundane map, first 25 rows:")
    print('\n'.join(full[:25]))
    print("answer with 1 expansion:", bfs_map(full))
