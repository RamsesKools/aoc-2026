import sys
from collections import deque
sys.path.insert(0, 'days/day10/solution-FH-Qwen4_35b_a3b_default')
import solution as s

DIRS = {'U': (0, -1), 'D': (0, 1), 'L': (-1, 0), 'R': (1, 0)}


def bfs_segment(grid, lo, hi, robots, shelters):
    """BFS over robots confined to columns [lo, hi] of the original grid."""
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
            ns = []
            for (x, y) in state:
                nx, ny = x + dx, y + dy
                ns.append((nx, ny) if (nx, ny) in walk else (x, y))
            ns = tuple(sorted(ns))
            if ns not in dist:
                dist[ns] = d + 1
                q.append(ns)
    return None


regions = s.parse_regions(s.INPUT.read_text())
totals = []
for idx, (grid, robots, shelters) in enumerate(regions, 1):
    height, width = len(grid), len(grid[0])
    wall_cols = [x for x in range(width) if all(grid[y][x] == '#' for y in range(height))]
    segs = []
    prev = -1
    for x in wall_cols + [width]:
        if x - prev > 1:
            segs.append((prev + 1, x - 1))
        prev = x
    costs = []
    for (a, b) in segs:
        rb = sorted(p for p in robots if a <= p[0] <= b)
        sh = sorted(p for p in shelters if a <= p[0] <= b)
        c = bfs_segment(grid, a, b, rb, sh)
        costs.append(c)
        print(f'region {idx} segment x {a}..{b}: {len(rb)} robots -> {c}', flush=True)
    totals.append(costs)
print('per-region segment costs:')
for idx, costs in enumerate(totals, 1):
    print(f'  region {idx}: {costs} sum={sum(c for c in costs if isinstance(c,int))}')
