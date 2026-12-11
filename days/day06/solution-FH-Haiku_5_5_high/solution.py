"""Day 6: rebuild the light grid from its connections.

Part 1: the ID of the light at the centre of the grid.
Part 2: orient the grid so lights 1, 2, 3 sit at fixed coordinates, then
        report the (x, y) coordinates of light 2026.

The connection graph is a square grid. Corners are the degree-2 lights.
Two corners that are one side apart (BFS distance N-1) give two distance
functions; together they yield (row, col) for every light.
"""
import math
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
INPUT = ROOT / "inputs" / "day06" / "puzzle_input.txt"

EXAMPLE = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""

PART2_FIXED = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
PART2_TARGET = 2026
EXAMPLE_FIXED = {1: (11, 20), 2: (10, 22), 3: (12, 20)}
EXAMPLE_TARGET = 7  # expected at (12, 22)


def parse(text):
    adj = {}
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        a, rest = line.split("-")
        a = int(a)
        adj.setdefault(a, set())
        for b in rest.split(","):
            b = int(b)
            adj.setdefault(b, set())
            adj[a].add(b)
            adj[b].add(a)
    return adj


def bfs(adj, src):
    dist = {src: 0}
    q = deque([src])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist


def layout(adj):
    """Return {light_id: (row, col)} with row/col in 0..N-1, verified."""
    n = math.isqrt(len(adj))
    if n * n != len(adj):
        raise ValueError(f"{len(adj)} lights is not a square grid")
    last = n - 1
    corners = [v for v in adj if len(adj[v]) == 2]
    if len(corners) != 4:
        raise ValueError(f"expected 4 corners, found {len(corners)}")
    a = corners[0]
    da = bfs(adj, a)
    b = next(c for c in corners[1:] if da[c] == last)
    db = bfs(adj, b)
    coords = {}
    for v in adj:
        # a = (0,0), b = (0,last): da = r + c, db = r + (last - c)
        c2 = da[v] - db[v] + last
        r2 = da[v] + db[v] - last
        if c2 % 2 or r2 % 2:
            raise ValueError("inconsistent coordinates")
        r, c = r2 // 2, c2 // 2
        if not (0 <= r <= last and 0 <= c <= last):
            raise ValueError("coordinate out of range")
        coords[v] = (r, c)
    if len(set(coords.values())) != len(adj):
        raise ValueError("coordinates are not unique")
    for u in adj:
        for v in adj[u]:
            ru, cu = coords[u]
            rv, cv = coords[v]
            if abs(ru - rv) + abs(cu - cv) != 1:
                raise ValueError("connection is not a grid step")
    return coords


def middle_light(adj):
    coords = layout(adj)
    n = round(math.sqrt(len(adj)))
    mid = n // 2
    inv = {rc: v for v, rc in coords.items()}
    return inv[(mid, mid)]


def orient(coords, fixed):
    """Find the square symmetry plus translation that puts `fixed` lights at
    their given (x, y). Returns {light_id: (x, y)}."""
    ids = list(fixed)
    for swap in (False, True):
        for sx in (1, -1):
            for sy in (1, -1):
                def T(rc, swap=swap, sx=sx, sy=sy):
                    r, c = rc
                    u, v = (c, r) if swap else (r, c)
                    return (sx * u, sy * v)
                a = ids[0]
                p0 = T(coords[a])
                tx = fixed[a][0] - p0[0]
                ty = fixed[a][1] - p0[1]
                def P(rc, T=T, tx=tx, ty=ty):
                    x, y = T(rc)
                    return (x + tx, y + ty)
                if all(P(coords[i]) == fixed[i] for i in ids):
                    return {v: P(rc) for v, rc in coords.items()}
    raise ValueError("no orientation matches the fixed lights")


def part2(adj, fixed, target):
    xy = orient(layout(adj), fixed)
    return xy[target]


def main():
    if "--example" in sys.argv:
        adj = parse(EXAMPLE)
        print("example part1:", middle_light(adj))
        print("example part2:", part2(adj, EXAMPLE_FIXED, EXAMPLE_TARGET))
        return
    adj = parse(INPUT.read_text())
    print("part1:", middle_light(adj))
    print("part2:", part2(adj, PART2_FIXED, PART2_TARGET))


if __name__ == "__main__":
    main()
