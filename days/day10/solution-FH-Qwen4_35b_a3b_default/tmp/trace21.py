import sys
from collections import deque
sys.path.insert(0, 'days/day10/solution-FH-Qwen4_35b_a3b_default')
import solution as s

ex = open('days/day10/part1.md').read().split('```text')[1].split('```')[0]
grid, robots, shelters = s.parse_regions(ex)[0]
walk = {(x, y) for y, row in enumerate(grid) for x, c in enumerate(row) if c in '.S@'}
DIRS = {'U': (0, -1), 'D': (0, 1), 'L': (-1, 0), 'R': (1, 0)}

# BFS to find the optimal sequence, then print it
start = tuple(sorted(robots))
goal = set(shelters)
parent = {start: None}
q = deque([start])
found = None
while q:
    state = q.popleft()
    if set(state) == goal:
        found = state
        break
    for name in DIRS:
        dx, dy = DIRS[name]
        ns = tuple(sorted((x + dx, y + dy) if (x + dx, y + dy) in walk else (x, y)
                          for x, y in state))
        if ns not in parent:
            parent[ns] = (state, name)
            q.append(ns)
# reconstruct
seq = []
cur = found
while parent[cur] is not None:
    prev, name = parent[cur]
    seq.append(name)
    cur = prev
seq.reverse()
print('optimal sequence:', ''.join(seq), 'len', len(seq))
# replay and print positions after each step
state = start
for i, name in enumerate(seq, 1):
    dx, dy = DIRS[name]
    state = tuple(sorted((x + dx, y + dy) if (x + dx, y + dy) in walk else (x, y)
                         for x, y in state))
    print(f'{i:2d} {name}: {state}')
