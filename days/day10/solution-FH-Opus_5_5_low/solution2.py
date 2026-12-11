import sys, heapq
from collections import deque
from math import prod
DIRS=[(0,1),(0,-1),(1,0),(-1,0)]
def solve(g):
    cells={(r,c):ch for r,l in enumerate(g) for c,ch in enumerate(l)}
    robots=tuple(p for p,ch in cells.items() if ch=='@')
    shel=set(p for p,ch in cells.items() if ch=='S')
    # distance to nearest shelter (each robot's own compartment)
    dist={s:0 for s in shel}; q=deque(shel)
    while q:
        r,c=q.popleft()
        for dr,dc in DIRS:
            n=(r+dr,c+dc)
            if cells.get(n,'#')!='#' and n not in dist: dist[n]=dist[(r,c)]+1; q.append(n)
    h=lambda st:max(dist[p] for p in st)
    best={robots:0}; pq=[(h(robots),0,robots)]
    while pq:
        f,gc,st=heapq.heappop(pq)
        if gc>best[st]: continue
        if all(p in shel for p in st) and len(set(st))==len(st): return gc
        for dr,dc in DIRS:
            ns=tuple((r+dr,c+dc) if cells.get((r+dr,c+dc),'#')!='#' else (r,c) for r,c in st)
            if gc+1<best.get(ns,1<<60):
                best[ns]=gc+1; heapq.heappush(pq,(gc+1+h(ns),gc+1,ns))
regs=[b.split('\n') for b in open(sys.argv[1] if len(sys.argv)>1 else 'inputs/day10/puzzle_input.txt').read().strip().split('\n\n')]
v=[]
for g in regs: v.append(solve(g)); print(v[-1],flush=True)
print(prod(v))
