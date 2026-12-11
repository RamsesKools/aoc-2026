import sys
from collections import defaultdict, deque
from pathlib import Path

def parse(text):
    g = defaultdict(set)
    for line in text.split("\n"):
        line = line.strip()
        if not line:
            continue
        a, b = line.split("-")
        a = int(a)
        g[a]
        for x in b.split(","):
            x = int(x)
            g[a].add(x); g[x].add(a)
    return g

def bfs(g, s):
    d = {s: 0}
    q = deque([s])
    while q:
        u = q.popleft()
        for v in g[u]:
            if v not in d:
                d[v] = d[u] + 1
                q.append(v)
    return d

def layout(g):
    n = round(len(g) ** 0.5)
    assert n * n == len(g), len(g)
    corners = [u for u in g if len(g[u]) == 2]
    assert len(corners) == 4, corners
    # embed: coordinates from distances to two adjacent corners
    c0 = corners[0]
    d0 = bfs(g, c0)
    # opposite corner is farthest
    opp = max(corners, key=lambda c: d0[c])
    adj = [c for c in corners if c not in (c0, opp)]
    da, db = bfs(g, adj[0]), bfs(g, adj[1])
    # with c0 at (0,0): x = d(c0)+d(adj1)... use: x+y=d0; adj0 at (n-1,0): (n-1-x)+y=da
    pos = {}
    for u in g:
        s = d0[u]; t = da[u]
        x2 = s - t + (n - 1)
        assert x2 % 2 == 0
        x = x2 // 2; y = s - x
        pos[u] = (x, y)
    assert len(set(pos.values())) == len(g)
    assert all(0 <= x < n and 0 <= y < n for x, y in pos.values())
    for u in g:
        for v in g[u]:
            assert abs(pos[u][0]-pos[v][0]) + abs(pos[u][1]-pos[v][1]) == 1
    assert sum(len(g[u]) for u in g) // 2 == 2 * n * (n - 1)
    return n, pos

def solve(g):
    n, pos = layout(g)
    assert n % 2 == 1
    m = (n - 1) // 2
    return next(u for u in g if pos[u] == (m, m))

def orient(g, targets):
    """Return positions after the unique flip/rotation/translation matching targets."""
    n, pos = layout(g)
    found = []
    for swap in (0, 1):
        for sx in (1, -1):
            for sy in (1, -1):
                def t(p):
                    x, y = p
                    if swap: x, y = y, x
                    return sx * x, sy * y
                (i0, c0) = next(iter(targets.items()))
                tx, ty = t(pos[i0])
                dx, dy = c0[0] - tx, c0[1] - ty
                if all((t(pos[i])[0] + dx, t(pos[i])[1] + dy) == c for i, c in targets.items()):
                    found.append({u: (t(p)[0] + dx, t(p)[1] + dy) for u, p in pos.items()})
    assert len(found) == 1, len(found)
    return found[0]

if __name__ == "__main__":
    ex = "7-8\n6-9,8\n1-4,6\n5-7,6,2\n9-2,4\n3-1\n8-3\n"
    assert solve(parse(ex)) == 6
    assert orient(parse(ex), {1: (11, 20), 2: (10, 22), 3: (12, 20)})[7] == (12, 22)
    root = Path(__file__).resolve().parents[3]
    g = parse((root / "inputs/day06/puzzle_input.txt").read_text())
    print("Part 1:", solve(g))
    o = orient(g, {1: (47, 30), 2: (29, 59), 3: (56, 35)})
    print("Part 2:", "%d,%d" % o[2026])
