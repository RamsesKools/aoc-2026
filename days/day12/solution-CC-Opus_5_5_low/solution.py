import sys, heapq
from parse import *
INF=float('inf')
L,R,U,D=0,1,2,3
def level0(rooms):
    out={}
    for k,(t,m) in rooms.items():
        ds=doors(m)
        out[k]=[[bfs(m,ds[a][0]).get(ds[b][0],INF) for b in range(4)] for a in range(4)]
    return out
def step(rooms,prev):
    out={}
    for k,(t,m) in rooms.items():
        n=len(t);res=[[INF]*4 for _ in range(4)]
        for a in range(4):
            dist={};pq=[]
            for i in range(n):
                cell={L:(i,0),R:(i,n-1),U:(0,i),D:(n-1,i)}[a]
                dist[(cell,a)]=0;heapq.heappush(pq,(0,cell,a))
            while pq:
                d,(r,c),s=heapq.heappop(pq)
                if d>dist.get(((r,c),s),INF):continue
                if s==L and c==0: res[a][L]=min(res[a][L],d)
                if s==R and c==n-1: res[a][R]=min(res[a][R],d)
                if s==U and r==0: res[a][U]=min(res[a][U],d)
                if s==D and r==n-1: res[a][D]=min(res[a][D],d)
                M=prev[t[r][c]]
                nb=[]
                for b in range(4):
                    if b!=s and M[s][b]<INF: nb.append((d+M[s][b],(r,c),b))
                dr,dc,ns={L:(0,-1,R),R:(0,1,L),U:(-1,0,D),D:(1,0,U)}[s]
                if 0<=r+dr<n and 0<=c+dc<n: nb.append((d+1,(r+dr,c+dc),ns))
                for nd,cl,b in nb:
                    if nd<dist.get((cl,b),INF):
                        dist[(cl,b)]=nd;heapq.heappush(pq,(nd,cl,b))
        out[k]=res
    return out
def solve(text,levels=8):
    rooms=parse(text);cur=level0(rooms)
    for _ in range(levels+1): cur=step(rooms,cur)
    return cur['T'][L][R]
def brute(text,levels):
    rooms=parse(text);g=[r for r in rooms['T'][0]]
    for _ in range(levels):
        n=len(rooms['T'][0])
        g=[''.join(rooms[ch][0][i] for ch in row) for row in g for i in range(n)]
    big=[''.join(rooms[ch][1][i] for ch in row) for row in g for i in range(len(rooms['T'][1]))]
    n=len(big);dist={};q=deque()
    for r in range(n):
        if big[r][0]=='.':dist[(r,0)]=0;q.append((r,0))
    while q:
        r,c=q.popleft()
        if c==n-1:return dist[(r,c)]
        for nr,nc in((r+1,c),(r-1,c),(r,c+1),(r,c-1)):
            if 0<=nr<n and 0<=nc<n and big[nr][nc]=='.' and (nr,nc) not in dist:
                dist[(nr,nc)]=dist[(r,c)]+1;q.append((nr,nc))
if __name__=='__main__':
    text=open(sys.argv[1]).read()
    if len(sys.argv)>2:
        for lv in range(int(sys.argv[2])+1): print(lv,brute(text,lv),solve(text,lv))
    else: print(solve(text))
