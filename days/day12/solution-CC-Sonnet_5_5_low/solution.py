import heapq, re, sys
from collections import deque
from pathlib import Path

INF = float("inf")
# nodes: 0=N 1=S 2=W 3=E 4=L(source) 5=R(sink)

def parse(text):
    rooms = {}
    parts = re.split(r'^Room "(.)":\s*$', text, flags=re.M)
    for i in range(1, len(parts), 2):
        lines = [l for l in parts[i + 1].split("\n")]
        blocks, cur = [], []
        for l in lines:
            l = l.strip()
            if l.startswith("```"):
                continue
            if l:
                cur.append(l)
            elif cur:
                blocks.append(cur); cur = []
            if len(blocks) == 2:
                break
        if cur and len(blocks) < 2:
            blocks.append(cur)
        rooms[parts[i]] = (blocks[0], blocks[1])
    return rooms

def base_matrix(g):
    n = len(g); m = n // 2
    cells = {0: (0, m), 1: (n - 1, m), 2: (m, 0), 3: (m, n - 1)}
    def bfs(srcs):
        d = {s: 0 for s in srcs if g[s[0]][s[1]] == "."}
        q = deque(d)
        while q:
            r, c = q.popleft()
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                p = (r + dr, c + dc)
                if 0 <= p[0] < n and 0 <= p[1] < n and g[p[0]][p[1]] == "." and p not in d:
                    d[p] = d[(r, c)] + 1; q.append(p)
        return d
    right = [(r, n - 1) for r in range(n)]
    M = [[INF] * 6 for _ in range(6)]
    for a in range(4):
        d = bfs([cells[a]])
        for b in range(4):
            M[a][b] = d.get(cells[b], INF)
        M[a][5] = min((d.get(p, INF) for p in right), default=INF)
    d = bfs([(r, 0) for r in range(n)])
    for b in range(4):
        M[4][b] = d.get(cells[b], INF)
    M[4][5] = min((d.get(p, INF) for p in right), default=INF)
    return M

def combine(grid, mats):
    """grid: list of strings of room names; mats: name -> 6x6 matrix. Returns 6x6 for the whole block."""
    n = len(grid); m = n // 2
    def nid(r, c, k): return (r * n + c) * 4 + k
    N = n * n * 4
    L, R = N, N + 1
    adj = [[] for _ in range(N + 2)]
    for r in range(n):
        for c in range(n):
            M = mats[grid[r][c]]
            for a in range(4):
                for b in range(4):
                    if a != b and M[a][b] < INF:
                        adj[nid(r, c, a)].append((nid(r, c, b), M[a][b]))
            if c + 1 < n:
                adj[nid(r, c, 3)].append((nid(r, c + 1, 2), 1))
                adj[nid(r, c + 1, 2)].append((nid(r, c, 3), 1))
            if r + 1 < n:
                adj[nid(r, c, 1)].append((nid(r + 1, c, 0), 1))
                adj[nid(r + 1, c, 0)].append((nid(r, c, 1), 1))
            if c == 0:
                for b in range(4):
                    if M[4][b] < INF: adj[L].append((nid(r, c, b), M[4][b]))
            if c == n - 1:
                for a in range(4):
                    if M[a][5] < INF: adj[nid(r, c, a)].append((R, M[a][5]))
            if n == 1:
                pass
    srcs = [nid(0, m, 0), nid(n - 1, m, 1), nid(m, 0, 2), nid(m, n - 1, 3), L]
    tgts = [nid(0, m, 0), nid(n - 1, m, 1), nid(m, 0, 2), nid(m, n - 1, 3)]
    out = [[INF] * 6 for _ in range(6)]
    for si, s in enumerate(srcs):
        dist = [INF] * (N + 2); dist[s] = 0
        pq = [(0, s)]
        while pq:
            d, u = heapq.heappop(pq)
            if d > dist[u]: continue
            for v, w in adj[u]:
                if d + w < dist[v]:
                    dist[v] = d + w; heapq.heappush(pq, (d + w, v))
        for b in range(4):
            out[si][b] = dist[tgts[b]] if not (si == b) else 0
        out[si][5] = dist[R]
    return out

def solve(text, exp):
    rooms = parse(text)
    mats = {k: base_matrix(v[1]) for k, v in rooms.items()}
    for _ in range(exp):
        mats = {k: combine(v[0], mats) for k, v in rooms.items()}
    return combine(rooms["T"][0], mats)[4][5]

if __name__ == "__main__":
    here = Path(__file__).resolve().parents[3]
    ex = (here / "days/day12/part1.md").read_text()
    print("example 0:", solve(ex, 0), "(40)")
    print("example 8:", solve(ex, 8), "(19472200)")
    print("answer:", solve((here / "inputs/day12/puzzle_input.txt").read_text(), 8))
