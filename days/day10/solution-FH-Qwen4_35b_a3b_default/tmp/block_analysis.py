import sys
from collections import deque
sys.path.insert(0, 'days/day10/solution-FH-Qwen4_35b_a3b_default')
import solution as s

ex = open('days/day10/part1.md').read().split('```text')[1].split('```')[0]
grid, robots, shelters = s.parse_regions(ex)[0]
walk = {(x, y) for y, row in enumerate(grid) for x, c in enumerate(row) if c in '.S@'}
D = {'U': (0, -1), 'D': (0, 1), 'L': (-1, 0), 'R': (1, 0)}

def bfs_block(rb, sh):
    """Shortest instruction sequence to get one robot to its shelter, as a string."""
    start = rb
    goal = set(sh)
    parent = {start: (None, None)}
    q = deque([start])
    while q:
        st = q.popleft()
        if set(st) == goal:
            # reconstruct
            seq = []
            cur = st
            while parent[cur][0] is not None:
                prev, name = parent[cur]
                seq.append(name)
                cur = prev
            return ''.join(reversed(seq))
        for name in D:
            dx, dy = D[name]
            ns = tuple(sorted((x + dx, y + dy) if (x + dx, y + dy) in walk else (x, y)
                              for x, y in st))
            if ns not in parent:
                parent[ns] = (st, name)
                q.append(ns)
    return None

rb = [robots[0]]
sh = [shelters[0]]
print('block 0 optimal:', bfs_block(rb, sh))
# What if we only require robot 0 to reach ANY shelter?
print()
# Check: can robot 0 reach the shelter of block 1?
print('robot 0 reachable tiles:', end=' ')
seen = {rb[0]}
q = deque([rb[0]])
while q:
    x, y = q.popleft()
    for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
        n = (x+dx, y+dy)
        if n in walk and n not in seen:
            seen.add(n); q.append(n)
print(sorted(seen))
