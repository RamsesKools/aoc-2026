from collections import deque
from heapq import heappush, heappop

def solve(text, limit=5000000):
    rows=text.splitlines()
    cells=[(x,y) for y,row in enumerate(rows) for x,c in enumerate(row) if c in '.@S']
    ix={p:i for i,p in enumerate(cells)}
    starts=tuple(sorted(ix[(x,y)] for y,row in enumerate(rows) for x,c in enumerate(row) if c=='@'))
    goals=tuple(sorted(ix[(x,y)] for y,row in enumerate(rows) for x,c in enumerate(row) if c=='S'))
    dirs=((0,-1),(0,1),(-1,0),(1,0))
    moves=[]
    for x,y in cells:
        moves.append(tuple(ix.get((x+dx,y),ix[(x,y)]) for dx,dy in dirs))
    reverse=[[] for _ in cells]
    for u in range(len(cells)):
        for a in range(4): reverse[moves[u][a]].append(u)
    ds=[]
    for goal in goals:
        d=[10**9]*len(cells); d[goal]=0; q=deque([goal])
        while q:
            v=q.popleft()
            for u in reverse[v]:
                if d[u]==10**9: d[u]=d[v]+1; q.append(u)
        ds.append(d)
    def heur(s): return max((ds[i][p] for i,p in enumerate(s)),default=0)
    heap=[(heur(starts),0,starts)]; best={starts:0}; expanded=0
    while heap:
        _,cost,s=heappop(heap)
        if best[s]!=cost: continue
        if s==goals: return cost,expanded
        expanded+=1
        if expanded>limit:return None,expanded
        for a in range(4):
            raw=[moves[p][a] for p in s]
            from collections import Counter
            counts=Counter(raw)
            t=tuple(sorted(p if counts[moves[p][a]]>1 else moves[p][a] for p in s))
            nc=cost+1
            if nc<best.get(t,10**9):
                best[t]=nc; heappush(heap,(nc+heur(t),nc,t))
    return None,expanded

if __name__=='__main__':
 ex='''###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################'''
 print(solve(ex))
