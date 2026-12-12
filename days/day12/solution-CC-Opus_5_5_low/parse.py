import re,sys
from collections import deque
def parse(text):
    rooms={}
    for m in re.finditer(r'Room "(.)":\n\n(.*?)\n\n(.*?)(?:\n\n|\n?$)', text, re.S):
        rooms[m.group(1)]=(m.group(2).split('\n'), m.group(3).split('\n'))
    return rooms
def doors(g):
    n=len(g)
    L=[(r,0) for r in range(n) if g[r][0]=='.']
    R=[(r,n-1) for r in range(n) if g[r][n-1]=='.']
    U=[(0,c) for c in range(n) if g[0][c]=='.']
    D=[(n-1,c) for c in range(n) if g[n-1][c]=='.']
    return [L,R,U,D]
def bfs(g,s):
    n=len(g);d={s:0};q=deque([s])
    while q:
        r,c=q.popleft()
        for nr,nc in((r+1,c),(r-1,c),(r,c+1),(r,c-1)):
            if 0<=nr<n and 0<=nc<n and g[nr][nc]=='.' and (nr,nc) not in d:
                d[(nr,nc)]=d[(r,c)]+1;q.append((nr,nc))
    return d
