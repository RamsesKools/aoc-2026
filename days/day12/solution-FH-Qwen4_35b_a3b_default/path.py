import sys
from collections import deque
sys.path.insert(0,'days/day12/solution-FH-Qwen4_35b_a3b_default')
from exp import EX, expand, render

def bfs_path(g):
    H=len(g); W=len(g[0])
    dist=[[-1]*W for _ in range(H)]
    par=[None]*0
    dq=deque(); parent={}
    for y in range(H):
        if g[y][0]=='.':
            dist[y][0]=0; dq.append((y,0)); parent[(y,0)]=None
    end=None
    while dq:
        y,x=dq.popleft(); d=dist[y][x]
        if x==W-1:
            end=(y,x); break
        for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
            ny,nx=y+dy,x+dx
            if 0<=ny<H and 0<=nx<W and g[ny][nx]=='.' and dist[ny][nx]<0:
                dist[ny][nx]=d+1; parent[(ny,nx)]=(y,x); dq.append((ny,nx))
    if end is None: return None,None
    path=[]
    cur=end
    while cur is not None:
        path.append(cur); cur=parent[cur]
    path.reverse()
    return dist[end[0]][end[1]], path

for k in (1,2):
    g=render(expand(EX['T']['g'],EX,k),EX)
    d,p=bfs_path(g)
    print('k',k,'len',len(g),'dist',d,'steps',len(p)-1)
    # coarse picture: mark every 5th cell
    H=len(g)
    step=max(1,H//60)
    for y in range(0,H,step):
        row=''.join('O' if (y,x) in set(p) else ('.' if g[y][x]=='.' else ' ') for x in range(0,len(g[0]),step))
        print(row)
