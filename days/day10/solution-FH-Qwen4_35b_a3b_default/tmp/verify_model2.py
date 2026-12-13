import sys
from collections import deque
sys.path.insert(0, 'days/day10/solution-FH-Qwen4_35b_a3b_default')
import solution as s

DIRS = {'U': (0, -1), 'D': (0, 1), 'L': (-1, 0), 'R': (1, 0)}


def bfs_segment(grid, lo, hi, robots, shelters):
    """BFS with robots confined to columns [lo, hi]; all rows kept."""
    walk = {(x, y) for y, row in enumerate(grid) for x, c in enumerate(row)
            if c in '.S@' and lo <= x <= hi}
    goal = set(shelters)
    start = tuple(sorted(robots))
    dist = {start: 0}
    q = deque([start])
    while q:
        state = q.popleft()
        d = dist[state]
        if set(state) == goal:
            return d
        for name in DIRS:
            dx, dy = DIRS[name]
            ns = tuple(sorted((x + dx, y + dy) if (x + dx, y + dy) in walk else (x, y)
                              for x, y in state))
            if ns not in dist:
                dist[ns] = d + 1
                q.append(ns)
    return None


def region_segments(grid, robots, shelters):
    height, width = len(grid), len(grid[0])
    wall_cols = [x for x in range(width) if all(grid[y][x] == '#' for y in range(height))]
    segs = []
    prev = -1
    for x in wall_cols + [width]:
        if x - prev > 1:
            segs.append((prev + 1, x - 1))
        prev = x
    out = []
    for (a, b) in segs:
        rb = sorted(p for p in robots if a <= p[0] <= b)
        sh = sorted(p for p in shelters if a <= p[0] <= b)
        out.append((a, b, rb, sh))
    return out


ex = open('days/day10/part1.md').read().split('```text')[1].split('```')[0]
for idx, (grid, robots, shelters) in enumerate(s.parse_regions(ex), 1):
    segs = region_segments(grid, robots, shelters)
    costs = [bfs_segment(grid, a, b, rb, sh) for (a, b, rb, sh) in segs]
    print(f'example {idx}: segments {[(a, b, c) for (a, b, _, _), c in zip(segs, costs)]} '
          f'sum={sum(c for c in costs if isinstance(c, int))}')
