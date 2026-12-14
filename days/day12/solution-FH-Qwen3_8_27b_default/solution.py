import heapq
from collections import deque

def parse_rooms(text):
    rooms = {}
    lines = text.strip().split('\n')
    i = 0
    while i < len(lines):
        if lines[i].startswith('Room "'):
            name = lines[i][6]
            i += 1
            while i < len(lines) and lines[i].strip() == '':
                i += 1
            template = []
            while i < len(lines) and lines[i].strip() != '':
                template.append(list(lines[i].strip()))
                i += 1
            while i < len(lines) and lines[i].strip() == '':
                i += 1
            shape = []
            while i < len(lines) and lines[i].strip() != '':
                shape.append(list(lines[i].strip()))
                i += 1
            rooms[name] = {'template': template, 'shape': shape}
        else:
            i += 1
    return rooms

SIDES = ['N','E','S','W']  # indices 0,1,2,3

def shape_matrix(shape):
    n = len(shape)
    ns = [c for c in range(n) if shape[0][c]=='.']
    sS = [c for c in range(n) if shape[n-1][c]=='.']
    wS = [r for r in range(n) if shape[r][0]=='.']
    eS = [r for r in range(n) if shape[r][n-1]=='.']
    assert len(ns)==1 and len(sS)==1 and len(wS)==1 and len(eS)==1, (ns,sS,wS,eS)
    doors = {'N':(0,ns[0]),'E':(eS[0],n-1),'S':(n-1,sS[0]),'W':(wS[0],0)}
    M = [[None]*4 for _ in range(4)]
    for s in range(4):
        sy,sx = doors[SIDES[s]]
        dist = [[10**9]*n for _ in range(n)]
        dq = deque([(sy,sx)]); dist[sy][sx]=0
        while dq:
            y,x = dq.popleft()
            for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
                ny,nx=y+dy,x+dx
                if 0<=ny<n and 0<=nx<n and shape[ny][nx]=='.' and dist[ny][nx]>dist[y][x]+1:
                    dist[ny][nx]=dist[y][x]+1; dq.append((ny,nx))
        for t in range(4):
            ty,tx = doors[SIDES[t]]
            M[s][t] = dist[ty][tx]
    return M

def expand_level(rooms, M):
    B = len(rooms[next(iter(rooms))]['template'])
    mid = (B-1)//2
    # outer door node coords for the BxB deployment: (i,j,side)
    outer = {'N':(0,mid,0), 'E':(mid,B-1,1), 'S':(B-1,mid,2), 'W':(mid,0,3)}
    newM = {}
    for c in rooms:
        tmpl = rooms[c]['template']
        def nid(i,j,s): return (i*B+j)*4 + s
        Nnodes = B*B*4
        adj = [dict() for _ in range(Nnodes)]
        def ae(a,b,w):
            if w < adj[a].get(b, 10**18):
                adj[a][b]=w; adj[b][a]=w
        for i in range(B):
            for j in range(B):
                Msub = M[tmpl[i][j]]
                for a in range(4):
                    for b in range(4):
                        ae(nid(i,j,a), nid(i,j,b), Msub[a][b])
                if j+1<B:
                    ae(nid(i,j,1), nid(i,j+1,3), 1)
                if i+1<B:
                    ae(nid(i,j,2), nid(i+1,j,0), 1)
        Mc = [[None]*4 for _ in range(4)]
        for s in range(4):
            src = nid(*outer[SIDES[s]])
            dist = [10**18]*Nnodes
            dist[src]=0
            pq=[(0,src)]
            while pq:
                d,u = heapq.heappop(pq)
                if d>dist[u]: continue
                for v,w in adj[u].items():
                    if dist[v]>d+w:
                        dist[v]=d+w
                        heapq.heappush(pq,(dist[v],v))
            for t in range(4):
                Mc[s][t] = dist[nid(*outer[SIDES[t]])]
        newM[c] = Mc
    return newM

def main():
    with open('inputs/day12/puzzle_input.txt') as f:
        text = f.read()
    rooms = parse_rooms(text)
    M = {c: shape_matrix(rooms[c]['shape']) for c in rooms}
    for _ in range(9):
        M = expand_level(rooms, M)
    # W(3) -> E(1)
    print(M['T'][3][1])

main()
