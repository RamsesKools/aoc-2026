import sys
from collections import deque
from fractions import Fraction
from math import isqrt
from pathlib import Path

EXAMPLE = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3"""


def parse(text):
    adj = {}
    for line in text.strip().splitlines():
        a, rest = line.strip().split("-")
        for b in rest.split(","):
            adj.setdefault(a, set()).add(b)
            adj.setdefault(b, set()).add(a)
    return adj


def bfs(adj, start):
    dist = {start: 0}
    q = deque([start])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist


def layout(adj):
    n = isqrt(len(adj))
    assert n * n == len(adj)
    corners = sorted(k for k, v in adj.items() if len(v) == 2)
    assert len(corners) == 4, corners
    a = corners[0]
    da = bfs(adj, a)
    b = next(c for c in corners if da[c] == n - 1)
    db = bfs(adj, b)
    # a=(0,0), b=(n-1,0): da=x+y, db=(n-1-x)+y
    pos = {}
    for k in adj:
        s = da[k] + (n - 1) - db[k]
        assert s % 2 == 0
        x = s // 2
        pos[k] = (x, da[k] - x)
    assert len(set(pos.values())) == len(adj)
    return n, pos


def part1(text):
    adj = parse(text)
    n, pos = layout(adj)
    assert n % 2 == 1, "even grid has no single middle"
    mid = (n // 2, n // 2)
    return next(k for k, p in pos.items() if p == mid)


def place(text, targets, query):
    """Fit the affine map grid coords -> target coords from 3 anchor lights."""
    adj = parse(text)
    _, pos = layout(adj)
    (a, ta), (b, tb), (c, tc) = targets.items()
    pa, pb, pc = pos[a], pos[b], pos[c]
    u = (pb[0] - pa[0], pb[1] - pa[1])
    v = (pc[0] - pa[0], pc[1] - pa[1])
    det = u[0] * v[1] - u[1] * v[0]
    assert det != 0
    du = (tb[0] - ta[0], tb[1] - ta[1])
    dv = (tc[0] - ta[0], tc[1] - ta[1])

    def apply(p):
        d = (p[0] - pa[0], p[1] - pa[1])
        alpha = Fraction(d[0] * v[1] - d[1] * v[0], det)
        beta = Fraction(u[0] * d[1] - u[1] * d[0], det)
        return tuple(ta[i] + alpha * du[i] + beta * dv[i] for i in range(2))

    # sanity: the map must be a similarity (orthogonal, uniform scale)
    o0, ox, oy = apply(pa), apply((pa[0] + 1, pa[1])), apply((pa[0], pa[1] + 1))
    e1 = (ox[0] - o0[0], ox[1] - o0[1])
    e2 = (oy[0] - o0[0], oy[1] - o0[1])
    assert e1[0] * e2[0] + e1[1] * e2[1] == 0, "not orthogonal"
    assert e1[0] ** 2 + e1[1] ** 2 == e2[0] ** 2 + e2[1] ** 2, "not uniform"
    return apply(pos[query]), (e1, e2)


def part2(text):
    r, basis = place(text, {"1": (47, 30), "2": (29, 59), "3": (56, 35)}, "2026")
    print("grid step vectors:", [tuple(map(str, e)) for e in basis])
    return ",".join(str(x) for x in r)


if __name__ == "__main__":
    assert part1(EXAMPLE) == "6", part1(EXAMPLE)
    ex, _ = place(EXAMPLE, {"1": (11, 20), "2": (10, 22), "3": (12, 20)}, "7")
    assert ex == (12, 22), ex
    print("examples ok")
    path = Path(__file__).resolve().parents[3] / "inputs" / "day06" / "puzzle_input.txt"
    print("Part 1:", part1(path.read_text()))
    print("Part 2:", part2(path.read_text()))
