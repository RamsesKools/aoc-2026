"""Region 2 broadcast BFS, fast encoding."""
import sys
import time
from collections import deque
sys.path.insert(0, 'days/day10/solution-FH-Qwen4_35b_a3b_default')
import solution as s

grid, robots, shelters = s.parse_regions(s.INPUT.read_text())[1]
width = len(grid[0])
height = len(grid)
walk = {(x, y) for y, row in enumerate(grid) for x, c in enumerate(row) if c in '.S@'}
goal = sorted(shelters)

# Encode a state as a tuple of x-coordinates sorted by row? Robots occupy
# distinct tiles; encode as 12 x-coordinates (each 0..72) -> big int.
# Use tuple of (x,y) sorted, encoded to int via x*100+y.
def encode(state):
    v = 0
    for (x, y) in state:
        v = v * 100 + (x * 7 + y)
    return v

start = tuple(sorted(robots))
dist = {encode(start): 0}
q = deque([start])
goal_set = set(goal)
t0 = time.time()
found = None
while q:
    state = q.popleft()
    d = dist[encode(state)]
    if set(state) == goal_set:
        found = d
        break
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        ns = tuple(sorted((x + dx, y + dy) if (x + dx, y + dy) in walk else (x, y)
                          for x, y in state))
        k = encode(ns)
        if k not in dist:
            dist[k] = d + 1
            q.append(ns)
    if len(dist) % 5_000_000 == 0:
        print(f'states {len(dist)} depth {d} elapsed {time.time()-t0:.0f}s', flush=True)
    if len(dist) > 400_000_000:
        print('cap', flush=True)
        break
print('found:', found, 'states:', len(dist), 'time', time.time()-t0)
