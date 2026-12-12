"""Day 6 - Obscured Airfield.

Part One: ID of the light exactly in the middle of the grid (graph median).
Part Two: after orienting the grid so lights 1,2,3 sit at given coordinates,
the coordinates of light 2026.

The instruction manual is an undirected graph that unfolds into a square N x N
grid of lights. We reconstruct a coordinate for every light, then for Part Two
find the D4 symmetry (rotation/reflection) that matches the required relative
positions of lights 1,2,3, apply it plus a translation, and read off light 2026.
"""
from collections import defaultdict, deque
import os

HERE = os.path.dirname(os.path.abspath(__file__))
INPUT = os.path.normpath(os.path.join(HERE, "..", "..", "..",
                                      "inputs", "day06", "puzzle_input.txt"))


def build_adjacency(path):
    adj = defaultdict(set)
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            left, right = line.split("-", 1)
            a = int(left)
            for x in right.split(","):
                if not x:
                    continue
                b = int(x)
                if b not in adj[a]:
                    adj[a].add(b)
                    adj[b].add(a)
    return adj


def bfs(source, adj):
    dist = {source: 0}
    q = deque([source])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist


def reconstruct_coords(adj):
    """Assign a (row, col) in [0, N-1]^2 to every light.

    Corners of the grid have degree 2. Pick one corner c, and a second corner
    that is N-1 away (shares an edge side). For any node, dist_to_c and
    dist_to_ref give its row and column.
    """
    corners = [n for n in adj if len(adj[n]) == 2]
    c = corners[0]
    dc = bfs(c, adj)
    N = len(adj)
    Ns = int(N ** 0.5)
    Nminus1 = Ns - 1
    ref = None
    for n in corners:
        if dc[n] == Nminus1:
            ref = n
            break
    assert ref is not None, "no corner sharing an edge with a corner"
    dr = bfs(ref, adj)
    coords = {}
    for node in adj:
        row = (dc[node] + dr[node] - Nminus1) // 2
        col = (dc[node] - dr[node] + Nminus1) // 2
        coords[node] = (row, col)
    return coords, Ns


def d4_maps(Ns):
    """The 8 symmetries (4 rotations x reflection) of the Ns x Ns square."""
    rots = [
        lambda r, c: (r, c),
        lambda r, c: (c, Ns - 1 - r),
        lambda r, c: (Ns - 1 - r, Ns - 1 - c),
        lambda r, c: (Ns - 1 - c, r),
    ]

    def refl(r, c):
        return (r, Ns - 1 - c)

    maps = []
    for rot in rots:
        def make(rot):
            def f(r, c):
                rr, rc = refl(r, c)
                return rot(rr, rc)
            return f
        maps.append(rot)
        maps.append(make(rot))
    return maps


def solve_part1(adj):
    """Graph median: node minimizing sum of distances to all others."""
    best = None
    best_sum = None
    for s in adj:
        dist = {s: 0}
        q = deque([s])
        total = 0
        while q:
            u = q.popleft()
            d = dist[u]
            total += d
            for v in adj[u]:
                if v not in dist:
                    dist[v] = d + 1
                    q.append(v)
        if best_sum is None or total < best_sum:
            best_sum = total
            best = s
    return best


def solve_part2(adj, targets):
    """Return (x, y) of light 2026 after the grid is oriented so lights 1,2,3
    land on the given target coordinates."""
    coords, Ns = reconstruct_coords(adj)
    s1, s2, s3 = coords[1], coords[2], coords[3]
    t1, t2, t3 = targets
    d21 = (t2[0] - t1[0], t2[1] - t1[1])
    d31 = (t3[0] - t1[0], t3[1] - t1[1])
    for f in d4_maps(Ns):
        x1, y1 = f(*s1)
        x2, y2 = f(*s2)
        x3, y3 = f(*s3)
        if (x2 - x1, y2 - y1) == d21 and (x3 - x1, y3 - y1) == d31:
            ox, oy = t1[0] - x1, t1[1] - y1
            rx, ry = f(*coords[2026])
            return rx + ox, ry + oy
    raise RuntimeError("no orientation matched the targets")


def main():
    adj = build_adjacency(INPUT)
    print("Part 1:", solve_part1(adj))
    x, y = solve_part2(adj, [(47, 30), (29, 59), (56, 35)])
    print(f"Part 2: {x},{y}")


if __name__ == "__main__":
    main()
