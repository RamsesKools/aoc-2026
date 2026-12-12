import sys, re, heapq
from collections import deque
from functools import lru_cache

def parse(text):
    rooms = {}
    for m in re.finditer(r'Room "(.)":\n\n((?:.+\n)+)\n((?:[#.]+\n?)+)', text):
        rooms[m.group(1)] = (m.group(2).split(), m.group(3).split())
    return rooms

SIDES = 'LRUD'
def doors(g):
    n = len(g)
    d = {}
    for s in SIDES:
        cells = [(r, 0) for r in range(n)] if s == 'L' else [(r, n-1) for r in range(n)] if s == 'R' else \
                [(0, c) for c in range(n)] if s == 'U' else [(n-1, c) for c in range(n)]
        o = [p for p in cells if g[p[0]][p[1]] == '.']
        assert len(o) == 1, (s, o)
        d[s] = o[0]
    return d

def bfs(g, start):
    n = len(g); dist = {start: 0}; q = deque([start])
    while q:
        r, c = q.popleft()
        for nr, nc in ((r+1,c),(r-1,c),(r,c+1),(r,c-1)):
            if 0 <= nr < n and 0 <= nc < n and g[nr][nc] == '.' and (nr,nc) not in dist:
                dist[(nr,nc)] = dist[(r,c)] + 1; q.append((nr,nc))
    return dist

def solve(rooms, top, levels):
    INF = float('inf')
    # M[(X,k)] = {(a,b): dist between center ports}, S = dist from any side-a opening to center port b
    M, S = {}, {}
    for X, (_, g) in rooms.items():
        d = doors(g)
        M[(X,-1)] = {(a,b): bfs(g, d[a]).get(d[b], INF) for a in SIDES for b in SIDES}
        S[(X,-1)] = dict(M[(X,-1)])
    def dij(grid, k, sources):
        n = len(grid); dist = {}; pq = []
        for node, dd in sources:
            heapq.heappush(pq, (dd, node))
        while pq:
            dd, node = heapq.heappop(pq)
            if node in dist: continue
            dist[node] = dd
            i, j, p = node
            c = grid[i][j]
            for b in SIDES:
                w = M[(c,k-1)][(p,b)]
                if w < INF and (i,j,b) not in dist: heapq.heappush(pq, (dd+w, (i,j,b)))
            ni, nj, np_ = {'L':(i,j-1,'R'),'R':(i,j+1,'L'),'U':(i-1,j,'D'),'D':(i+1,j,'U')}[p]
            if 0 <= ni < n and 0 <= nj < n and (ni,nj,np_) not in dist:
                heapq.heappush(pq, (dd+1, (ni,nj,np_)))
        return dist
    def center(n, s):
        h = n//2
        return {'L':(h,0),'R':(h,n-1),'U':(0,h),'D':(n-1,h)}[s]
    def side_cells(n, s):
        return [center(n, s)[:0] + ((r,0) if s=='L' else (r,n-1) if s=='R' else (0,r) if s=='U' else (n-1,r)) for r in range(n)]
    for k in range(0, levels+1):
        for X, (grid, _) in rooms.items():
            n = len(grid)
            M[(X,k)] = {}; S[(X,k)] = {}
            for a in SIDES:
                ci, cj = center(n, a)
                dist = dij(grid, k, [((ci,cj,a), 0)])
                for b in SIDES:
                    bi, bj = center(n, b)
                    M[(X,k)][(a,b)] = dist.get((bi,bj,b), INF)
                src = [((i,j,p), S[(grid[i][j],k-1)][(a,p)]) for i,j in side_cells(n,a) for p in SIDES]
                dist = dij(grid, k, src)
                for b in SIDES:
                    bi, bj = center(n, b)
                    S[(X,k)][(a,b)] = dist.get((bi,bj,b), INF)
    # final: left set to right set of top at level `levels`
    grid = rooms[top][0]; n = len(grid); k = levels
    src = [((i,j,p), S[(grid[i][j],k-1)][('L',p)]) for i,j in side_cells(n,'L') for p in SIDES]
    dist = dij(grid, k, src)
    return min(d + S[(grid[i][j],k-1)][('R',p)] for (i,j,p), d in dist.items() if j == n-1)

def expand(rooms, top, levels):
    m = rooms[top][0]
    for _ in range(levels):
        m = [''.join(rooms[ch][0][r] for ch in row) for row in m for r in range(len(rooms[top][0]))]
    s = len(rooms[top][1])
    return [''.join(rooms[ch][1][r] for ch in row) for row in m for r in range(s)]

def brute(rooms, top, levels):
    g = expand(rooms, top, levels); n = len(g)
    dist = [[-1]*n for _ in range(n)]; q = deque()
    for r in range(n):
        if g[r][0] == '.': dist[r][0] = 0; q.append((r,0))
    while q:
        r, c = q.popleft()
        if c == n-1: return dist[r][c]
        for nr, nc in ((r+1,c),(r-1,c),(r,c+1),(r,c-1)):
            if 0 <= nr < n and 0 <= nc < n and g[nr][nc] == '.' and dist[nr][nc] < 0:
                dist[nr][nc] = dist[r][c] + 1; q.append((nr,nc))

if __name__ == '__main__':
    rooms = parse(open(sys.argv[1]).read())
    top = sys.argv[2] if len(sys.argv) > 2 else 'T'
    if len(sys.argv) > 3:
        for L in range(int(sys.argv[3])+1):
            print(L, solve(rooms, top, L), brute(rooms, top, L))
    else:
        print(solve(rooms, top, 8))
