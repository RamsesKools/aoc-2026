import sys, heapq, re
from collections import deque
INF=10**18
def parse(t):
    rooms={}
    for m in re.finditer(r'Room "(.)":\n\n(.*?)\n\n(.*?)(?=\n\nRoom|\Z)',t.strip()+"\n",re.S):
        rooms[m[1]]=(m[2].split("\n"),m[3].strip().split("\n"))
    return rooms
# terminals: 0 N,1 S,2 W,3 E,4 L,5 R
def base(g):
    n=len(g)
    def door(cells): return [c for c in cells if g[c[0]][c[1]]=='.']
    T=[door([(0,j) for j in range(n)]),door([(n-1,j) for j in range(n)]),
       door([(i,0) for i in range(n)]),door([(i,n-1) for i in range(n)])]
    T=[t[0] for t in T]
    srcs=[T[0],T[1],T[2],T[3]]
    M=[[INF]*6 for _ in range(6)]
    def bfs(starts):
        d={s:0 for s in starts};q=deque(starts)
        while q:
            a,b=q.popleft()
            for x,y in((a+1,b),(a-1,b),(a,b+1),(a,b-1)):
                if 0<=x<n and 0<=y<n and g[x][y]=='.' and (x,y) not in d:
                    d[(x,y)]=d[(a,b)]+1;q.append((x,y))
        return d
    L=[(i,0) for i in range(n) if g[i][0]=='.'];R=[(i,n-1) for i in range(n) if g[i][n-1]=='.']
    pts=T+[None,None]
    for i in range(6):
        d=bfs(T[i:i+1] if i<4 else (L if i==4 else R))
        for j in range(4): M[i][j]=d.get(T[j],INF)
        M[i][4]=min([d.get(c,INF) for c in L]);M[i][5]=min([d.get(c,INF) for c in R])
        M[i][i]=0
    return M
def level(grid,prev):
    n=len(grid);mid=n//2
    idx=lambda r,c,t:(r*n+c)*6+t
    adj=[[] for _ in range(n*n*6)]
    for r in range(n):
        for c in range(n):
            M=prev[grid[r][c]]
            for i in range(6):
                for j in range(6):
                    if i!=j and M[i][j]<INF: adj[idx(r,c,i)].append((idx(r,c,j),M[i][j]))
            if r+1<n:
                adj[idx(r,c,1)].append((idx(r+1,c,0),1));adj[idx(r+1,c,0)].append((idx(r,c,1),1))
            if c+1<n:
                adj[idx(r,c,3)].append((idx(r,c+1,2),1));adj[idx(r,c+1,2)].append((idx(r,c,3),1))
    def term(t):
        return {0:[idx(0,mid,0)],1:[idx(n-1,mid,1)],2:[idx(mid,0,2)],3:[idx(mid,n-1,3)],
                4:[idx(r,0,4) for r in range(n)],5:[idx(r,n-1,5) for r in range(n)]}[t]
    M=[[INF]*6 for _ in range(6)]
    for i in range(6):
        d={s:0 for s in term(i)};pq=[(0,s) for s in d]
        while pq:
            w,u=heapq.heappop(pq)
            if w>d[u]:continue
            for v,c in adj[u]:
                if w+c<d.get(v,INF): d[v]=w+c;heapq.heappush(pq,(w+c,v))
        for j in range(6): M[i][j]=min(d.get(s,INF) for s in term(j))
    return M
def solve(t,k,root):
    rooms=parse(t)
    cur={r:base(m) for r,(a,m) in rooms.items()}
    for _ in range(k+1):
        cur={r:level(rooms[r][0],cur) for r in rooms}
    return cur[root][4][5]
if __name__=="__main__":
    f=sys.argv[1] if len(sys.argv)>1 else "inputs/day12/puzzle_input.txt"
    k=int(sys.argv[2]) if len(sys.argv)>2 else 8
    print(solve(open(f).read(),k,"T"))
