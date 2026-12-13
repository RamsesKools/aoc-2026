import sys, time
from collections import deque
sys.path.insert(0, 'days/day10/solution-FH-Qwen4_35b_a3b_default')
import solution as s

DIRS = {'U': (0, -1), 'D': (0, 1), 'L': (-1, 0), 'R': (1, 0)}


def encode(state):
    return sum(p[0] * 100 + p[1] for p in state)


def bfs(grid, robots, shelters, cap):
    walk = {(x, y) for y, row in enumerate(grid) for x, c in enumerate(row)
            if c in '.S@'}
    goal = set(shelters)
    start = tuple(sorted(robots))
    dist = {encode(start): 0}
    q = deque([start])
    while q:
        state = q.popleft()
        d = dist[encode(state)]
        if set(state) == goal:
            return d
        for name in DIRS:
            dx, dy = DIRS[name]
            ns = tuple(sorted((x + dx, y + dy) if (x + dx, y + dy) in walk
                              else (x, y) for x, y in state))
            k = encode(ns)
            if k not in dist:
                dist[k] = d + 1
                q.append(ns)
        if len(dist) > cap:
            return 'cap'
    return None


grid, robots, shelters = s.parse_regions(s.INPUT.read_text())[1]
t0 = time.time()
ans = bfs(grid, robots, shelters, 200_000_000)
print(f'region 2 -> {ans} in {time.time() - t0:.1f}s', flush=True)
