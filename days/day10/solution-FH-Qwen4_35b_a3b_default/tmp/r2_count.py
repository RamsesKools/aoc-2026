import sys
sys.path.insert(0, 'days/day10/solution-FH-Qwen4_35b_a3b_default')
import solution as s
from collections import deque

DIRS = {'U': (0, -1), 'D': (0, 1), 'L': (-1, 0), 'R': (1, 0)}
grid, robots, shelters = s.parse_regions(s.INPUT.read_text())[1]
walk = {(x, y) for y, row in enumerate(grid) for x, c in enumerate(row) if c in '.S@'}
start = tuple(sorted(robots))
goal = set(shelters)
dist = {start: 0}
q = deque([start])
found = None
while q:
    state = q.popleft()
    d = dist[state]
    if set(state) == goal:
        found = d
        break
    for name in DIRS:
        dx, dy = DIRS[name]
        ns = tuple(sorted((x + dx, y + dy) if (x + dx, y + dy) in walk else (x, y)
                          for x, y in state))
        if ns not in dist:
            dist[ns] = d + 1
            q.append(ns)
    if len(dist) % 2_000_000 == 0:
        print('states:', len(dist), 'depth:', d, flush=True)
print('found:', found, 'states:', len(dist))
