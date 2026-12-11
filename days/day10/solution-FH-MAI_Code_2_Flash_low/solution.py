from heapq import heappush, heappop
from collections import deque
from pathlib import Path

DIRS = ((-1,0),(1,0),(0,-1),(0,1))


def broadcast_answer(region):
    grid=region.splitlines(); h=len(grid); w=len(grid[0])
    start=tuple(sorted((r,c) for r in range(h) for c in range(w) if grid[r][c]=='@'))
    shelters=tuple(sorted((r,c) for r in range(h) for c in range(w) if grid[r][c]=='S'))
    shelter_set=set(shelters)

    dist_to_shelters={}
    for s in shelters:
        d={s:0}; q=deque([s])
        while q:
            r,c=q.popleft()
            for dr,dc in DIRS:
                n=(r+dr,c+dc)
                if 0<=n[0]<h and 0<=n[1]<w and grid[n[0]][n[1]]!='#' and n not in d:
                    d[n]=d[(r,c)]+1; q.append(n)
        dist_to_shelters[s]=d

    def heuristic(state):
        n=len(state)
        # max shortest distance over a minimum perfect matching
        costs=[[dist_to_shelters[s].get(p,10**9) for s in shelters] for p in state]
        dp=[10**9]*(1<<n); dp[0]=0
        for i,row in enumerate(costs):
            ndp=dp[:]
            for mask,val in enumerate(dp):
                if val<10**9:
                    for j,c in enumerate(row):
                        if not mask>>j&1:
                            nm=mask|(1<<j); ndp[nm]=min(ndp[nm],val+c)
            dp=ndp
        best=dp[-1]
        if best>=10**9:return best
        # Sum matching / n is an additional lower bound, but max matching
        # is stronger because one broadcast instruction advances every robot at most one step.
        maxima=[]
        for i,p in enumerate(state):
            rs=min((dist_to_shelters[s].get(p,10**9) for s in shelters),default=10**9)
            maxima.append(rs)
        return max(maxima)

    front=[]; heappush(front,(heuristic(start),0,start)); best={start:0}
    while front:
        _,d,state=heappop(front)
        if best[state]!=d: continue
        if all(p in shelter_set for p in state): return d
        occupied=set(state)
        for dr,dc in DIRS:
            proposed=[]
            for r,c in state:
                nr,nc=r+dr,c+dc
                if 0<=nr<h and 0<=nc<w and grid[nr][nc]!='#' and (nr,nc) not in occupied:
                    proposed.append((nr,nc))
                else: proposed.append((r,c))
            ns=tuple(sorted(proposed))
            nd=d+1
            if nd<best.get(ns,10**18):
                best[ns]=nd
                heappush(front,(nd+heuristic(ns),nd,ns))
    raise RuntimeError('No broadcast solution')


if __name__=='__main__':
    text=Path('inputs/day10/puzzle_input.txt').read_text()
    vals=[broadcast_answer(r) for r in text.strip().split('\n\n') if r.strip()]
    print(*vals)
    product=1
    for v in vals:product*=v
    print('product',product)
