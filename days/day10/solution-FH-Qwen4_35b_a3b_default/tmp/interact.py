import sys
from collections import deque
sys.path.insert(0, 'days/day10/solution-FH-Qwen4_35b_a3b_default')
import solution as s

ex = open('days/day10/part1.md').read().split('```text')[1].split('```')[0]
grid, robots, shelters = s.parse_regions(ex)[0]
walk = {(x, y) for y, row in enumerate(grid) for x, c in enumerate(row) if c in '.S@'}
DIRS = {'U': (0, -1), 'D': (0, 1), 'L': (-1, 0), 'R': (1, 0)}

def bfs(grid, robots, shelters, lo=None, hi=None):
    walk = {(x, y) for y, row in enumerate(grid) for x, c in enumerate(row)
            if c in '.S@' and (lo is None or lo <= x <= hi)}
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

# Example region 1: 3 blocks, each 1 robot + 1 shelter.
# Whole = 21. Per-block = 8+8+12 = 28. So interaction matters!
# Why? Because robots can block each other? No - they're in separate components.
# Wait, maybe a robot can move into ANOTHER block's tiles?
print('walk tiles by column:')
for x in range(len(grid[0])):
    col = [(y, grid[y][x]) for y in range(len(grid)) if grid[y][x] != '#']
    if col:
        print(f'  col {x}: {col}')
