import sys
from collections import deque
sys.path.insert(0,'days/day12/solution-FH-Qwen4_35b_a3b_default')
from exp import EX, expand, render

def bfs(g):
    H=len(g); W=len(g[0])
    seen=bytearray(H*W)
    dq=deque()
    for y in range(H):
        if g[y][0]=='.':
            seen[y*W]=1; dq.append((y,0))
    while dq:
        y,x=dq.popleft()
        if x==W-1: return (y*0)+ seen[y*W+x]-1+0 if False else 0
        d=seen[y*W+x]-1
        for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
            ny,nx=y+dy,x+dx
            if 0<=ny<H and 0<=nx<W and g[ny][nx]=='.' and not seen[ny*W+nx]:
                seen[ny*W+nx]=d+2
                dq.append((ny,nx))
    return None

def answer(g):
    H=len(g); W=len(g[0])
    dist=[[-1]*W for _ in range(H)]
    dq=deque()
    for y in range(H):
        if g[y][0]=='.':
            dist[y][0]=0; dq.append((y,0))
    while dq:
        y,x=dq.popleft(); d=dist[y][x]
        if x==W-1: return d
        for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
            ny,nx=y+dy,x+dx
            if 0<=ny<H and 0<=nx<W and g[ny][nx]=='.' and dist[ny][nx]<0:
                dist[ny][nx]=d+1; dq.append((ny,nx))
    return None

for k in range(0,4):
    g=render(expand(EX['T']['g'],EX,k),EX)
    print(k, len(g), answer(g), flush=True)
