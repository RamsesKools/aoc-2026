import sys, heapq
from collections import deque
from itertools import permutations
from math import prod
from functools import lru_cache

def bfs(g, s):
    d = {s: 0}; q = deque([s])
    while q:
        r, c = q.popleft()
        for nr, nc in ((r+1,c),(r-1,c),(r,c+1),(r,c-1)):
            if 0<=nr<len(g) and 0<=nc<len(g[nr]) and g[nr][nc] != '#' and (nr,nc) not in d:
                d[(nr,nc)] = d[(r,c)]+1; q.append((nr,nc))
    return d

def region(g):
    cells = [(r,c,ch) for r,row in enumerate(g) for c,ch in enumerate(row)]
    robots = [(r,c) for r,c,ch in cells if ch=='@']
    shel = [(r,c) for r,c,ch in cells if ch=='S']
    INF = 10**9
    cost = []
    comps = set()
    for rb in robots:
        d = bfs(g, rb)
        comps.add(frozenset(k for k in d))
        cost.append([d.get(s, INF) for s in shel])
    @lru_cache(None)
    def f(i, used):
        if i == len(robots): return 0
        return min((cost[i][j] + f(i+1, used | 1<<j) for j in range(len(shel)) if not used>>j&1), default=INF)
    if len(comps) != len(robots): print("shared component!", file=sys.stderr)
    return f(0, 0)

text = open(sys.argv[1] if len(sys.argv)>1 else "inputs/day10/puzzle_input.txt").read()
vals = [region(b.splitlines()) for b in text.strip().split("\n\n")]
print(vals, prod(vals))

def broadcast(g):
    robots = tuple((r,c) for r,row in enumerate(g) for c,ch in enumerate(row) if ch=='@')
    shel = {(r,c) for r,row in enumerate(g) for c,ch in enumerate(row) if ch=='S'}
    # distance to nearest shelter (each robot is alone in its compartment)
    dist = {}
    for s in shel:
        for k, v in bfs(g, s).items():
            dist[k] = min(dist.get(k, 10**9), v)
    def mv(p, dr, dc):
        n = (p[0]+dr, p[1]+dc)
        return n if g[n[0]][n[1]] != '#' else p
    h = lambda st: max(dist[p] for p in st)
    best = {robots: 0}
    pq = [(h(robots), 0, robots)]
    while pq:
        f, d, st = heapq.heappop(pq)
        if d > best[st]: continue
        if all(p in shel for p in st): return d
        for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
            ns = tuple(mv(p, dr, dc) for p in st)
            if d+1 < best.get(ns, 10**9):
                best[ns] = d+1
                heapq.heappush(pq, (d+1+h(ns), d+1, ns))

vals2 = [broadcast(b.splitlines()) for b in text.strip().split("\n\n")]
print(vals2, prod(vals2))
