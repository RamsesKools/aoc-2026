import heapq, re, sys, os
from collections import deque

INF = float('inf')
L, R, U, D, S, T = range(6)   # door nodes + "any left-edge start" + "any right-edge end"


def parse(text):
    lines = [l for l in text.split('\n') if not l.startswith('```')]
    rooms = {}
    i = 0
    while i < len(lines):
        m = re.match(r'Room "(.)":', lines[i])
        if m:
            i += 1
            while not lines[i].strip(): i += 1
            rec = []
            while lines[i].strip(): rec.append(lines[i].strip()); i += 1
            while not lines[i].strip(): i += 1
            mun = []
            while i < len(lines) and lines[i].strip(): mun.append(lines[i].strip()); i += 1
            rooms[m.group(1)] = (rec, mun)
        else:
            i += 1
    return rooms


def mundane_matrix(g):
    n = len(g)
    pos = [(next(r for r in range(n) if g[r][0] == '.'), 0),
           (next(r for r in range(n) if g[r][n-1] == '.'), n-1),
           (0, next(c for c in range(n) if g[0][c] == '.')),
           (n-1, next(c for c in range(n) if g[n-1][c] == '.'))]
    M = [[INF]*6 for _ in range(6)]
    for a in range(4):
        d = {pos[a]: 0}; q = deque([pos[a]])
        while q:
            r, c = q.popleft()
            for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
                x, y = r+dr, c+dc
                if 0 <= x < n and 0 <= y < n and g[x][y] == '.' and (x, y) not in d:
                    d[(x, y)] = d[(r, c)]+1; q.append((x, y))
        for b in range(4):
            M[a][b] = d.get(pos[b], INF)
    # only one opening per wall -> any-left == L door, any-right == R door
    for a in range(4):
        M[S][a] = M[a][S] = M[L][a]
        M[T][a] = M[a][T] = M[R][a]
    M[S][T] = M[T][S] = M[L][R]
    M[S][S] = M[T][T] = 0
    return M


def expand(rec, mats):
    """matrix of a recursive block whose children grid is rec, given child matrices."""
    n = len(rec)
    mid = lambda k: k  # door positions are looked up below
    # door node ids: (r,c,d); super S,T as ('S'),('T')
    adj = {}
    def add(u, v, w):
        if w == INF: return
        adj.setdefault(u, []).append((v, w)); adj.setdefault(v, []).append((u, w))
    for r in range(n):
        for c in range(n):
            m = mats[rec[r][c]]
            for a in range(4):
                for b in range(a+1, 4):
                    add((r,c,a), (r,c,b), m[a][b])
            if c == 0:
                for a in range(4): add('S', (r,c,a), m[S][a])
            if c == n-1:
                for a in range(4): add('T', (r,c,a), m[T][a])
            if c+1 < n: add((r,c,R), (r,c+1,L), 1)
            if r+1 < n: add((r,c,D), (r+1,c,U), 1)
    # NB: n==1 corner cases (S->T through one child) not needed here (n>1)
    # block doors: single door per wall, located at the child's door in the middle
    # Find door positions: the block's door on each side is the child door at the
    # position whose chain reaches the wall; all rooms have it at the middle index.
    k = n // 2
    nodes = [(k, 0, L), (k, n-1, R), (0, k, U), (n-1, k, D)]
    def dij(src):
        dist = {src: 0}; h = [(0, 0, src)]; cnt = 0
        while h:
            d0, _, u = heapq.heappop(h)
            if d0 > dist[u]: continue
            for v, w in adj.get(u, ()):
                if d0+w < dist.get(v, INF):
                    dist[v] = d0+w; cnt += 1; heapq.heappush(h, (d0+w, cnt, v))
        return dist
    ids = nodes + ['S', 'T']
    M = [[INF]*6 for _ in range(6)]
    for a in range(6):
        d = dij(ids[a])
        for b in range(6):
            M[a][b] = d.get(ids[b], INF)
    return M


def solve(rooms, expansions, root='T'):
    mats = {k: mundane_matrix(v[1]) for k, v in rooms.items()}
    # level 1 = the recursive grid deployed in mundane mode (zero expansions)
    for _ in range(expansions + 1):
        mats = {k: expand(v[0], mats) for k, v in rooms.items()}
    return mats[root][S][T]


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.join(here, '..', '..', '..')
    # example from part1.md
    md = open(os.path.join(root, 'days/day12/part1.md')).read()
    ex = parse(md)
    print('example', solve(ex, 0), 'expect 40;', solve(ex, 8), 'expect 19472200')
    rooms = parse(open(os.path.join(root, 'inputs/day12/puzzle_input.txt')).read())
    print('real 0 exp', solve(rooms, 0), 'real 1 exp', solve(rooms, 1))
    print('part1', solve(rooms, 8))


if __name__ == '__main__':
    main()
