import sys
from collections import deque
sys.path.insert(0, 'days/day10/solution-FH-Qwen4_35b_a3b_default')
import solution as s

DIRS = {'U': (0, -1), 'D': (0, 1), 'L': (-1, 0), 'R': (1, 0)}
grid, robots, shelters = s.parse_regions(s.INPUT.read_text())[1]
walk = {(x, y) for y, row in enumerate(grid) for x, c in enumerate(row) if c in '.S@'}
print('walk tiles:', len(walk))
print('robots:', robots)
print('shelters:', shelters)
start = tuple(sorted(robots))
goal = set(shelters)
print('start set == goal?', set(start) == goal)

def step(state, name):
    dx, dy = DIRS[name]
    return tuple(sorted((x + dx, y + dy) if (x + dx, y + dy) in walk else (x, y)
                        for x, y in state))

# BFS but only count states, no goal found?
dist = {start: 0}
q = deque([start])
levels = {}
while q:
    state = q.popleft()
    d = dist[state]
    levels[d] = levels.get(d, 0) + 1
    for name in DIRS:
        ns = step(state, name)
        if ns not in dist:
            dist[ns] = d + 1
            q.append(ns)
print('total states:', len(dist), 'max depth:', max(levels))
print('goal reachable?', any(set(st) == goal for st in dist))
