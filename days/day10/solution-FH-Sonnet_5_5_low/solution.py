import sys, os
from collections import deque
from functools import lru_cache
def bfs(g,s):
    d={s:0};q=deque([s])
    while q:
        r,c=q.popleft()
        for dr,dc in((1,0),(-1,0),(0,1),(0,-1)):
            n=(r+dr,c+dc)
            if n not in d and g[n[0]][n[1]]!='#':
                d[n]=d[(r,c)]+1;q.append(n)
    return d
def region(txt):
    g=txt.split('\n')
    R=[(i,j) for i,l in enumerate(g) for j,ch in enumerate(l) if ch=='@']
    S=[(i,j) for i,l in enumerate(g) for j,ch in enumerate(l) if ch=='S']
    INF=10**9
    D=[]
    for r in R:
        d=bfs(g,r);D.append([d.get(s,INF) for s in S])
    n=len(R);m=len(S)
    @lru_cache(None)
    def f(i,mask):
        if i==n:return 0
        return min((D[i][j]+f(i+1,mask|1<<j) for j in range(m) if not mask>>j&1),default=INF)
    return f(0,0)
import heapq
def region2(txt):
    g=txt.split('\n')
    R=tuple(sorted((i,j) for i,l in enumerate(g) for j,ch in enumerate(l) if ch=='@'))
    S={(i,j) for i,l in enumerate(g) for j,ch in enumerate(l) if ch=='S'}
    # reverse bfs from shelters for single-robot heuristic
    d={s:0 for s in S};q=deque(S)
    while q:
        p=q.popleft()
        for dr,dc in((1,0),(-1,0),(0,1),(0,-1)):
            n=(p[0]+dr,p[1]+dc)
            if g[n[0]][n[1]]!='#' and n not in d:d[n]=d[p]+1;q.append(n)
    h=lambda st:max(d[p] for p in st)
    best={R:0};pq=[(h(R),0,R)]
    while pq:
        f,gc,st=heapq.heappop(pq)
        if best.get(st)!=gc:continue
        if all(p in S for p in st):return gc
        for dr,dc in((1,0),(-1,0),(0,1),(0,-1)):
            occ=set(st)
            for p in sorted(st,key=lambda p:-(p[0]*dr+p[1]*dc)):
                n=(p[0]+dr,p[1]+dc)
                if g[n[0]][n[1]]!='#' and n not in occ:
                    occ.discard(p);occ.add(n)
            t=tuple(sorted(occ));ng=gc+1
            if t not in best or best[t]>ng:
                best[t]=ng;heapq.heappush(pq,(ng+h(t),ng,t))
def main2(t):
    res=1
    for reg in t.split('\n\n'):res*=region2(reg)
    return res
def main():
    p=os.path.join(os.path.dirname(__file__),'../../../inputs/day10/puzzle_input.txt')
    t=open(sys.argv[1] if len(sys.argv)>1 else p).read().strip()
    res=1
    for reg in t.split('\n\n'): res*=region(reg)
    print(res)
    print(main2(t))
main()
