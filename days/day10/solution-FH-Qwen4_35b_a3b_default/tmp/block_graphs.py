import sys
from collections import deque
sys.path.insert(0, 'days/day10/solution-FH-Qwen4_35b_a3b_default')
import solution as s

grid, robots, shelters = s.parse_regions(s.INPUT.read_text())[1]
height, width = len(grid), len(grid[0])
wall_cols = [x for x in range(width) if all(grid[y][x] == '#' for y in range(height))]
blocks = []
prev = -1
for x in wall_cols + [width]:
    if x - prev > 1:
        blocks.append((prev + 1, x - 1))
    prev = x

DIRS = {'U': (0, -1), 'D': (0, 1), 'L': (-1, 0), 'R': (1, 0)}
for (a, b) in blocks:
    rb = sorted(p for p in robots if a <= p[0] <= b)[0]
    sh = sorted(p for p in shelters if a <= p[0] <= b)[0]
    walk = {(x, y) for y, row in enumerate(grid) for x, c in enumerate(row)
            if c in '.S@' and a <= x <= b}
    # Build the reachable graph and find shortest path to shelter
    dist = {rb: 0}
    q = deque([rb])
    parent = {rb: None}
    while q:
        x, y = q.popleft()
        for name, (dx, dy) in DIRS.items():
            n = (x + dx, y + dy)
            if n in walk and n not in dist:
                dist[n] = dist[(x, y)] + 1
                parent[n] = ((x, y), name)
                q.append(n)
    # reconstruct path to shelter
    path = []
    cur = sh
    while parent[cur] is not None:
        prev_p, name = parent[cur]
        path.append(name)
        cur = prev_p
    path.reverse()
    print(f'block x {a}..{b}: robot {rb} shelter {sh} shortest {"".join(path)} len {len(path)}')
