"""Advent of Code 2026 day 6: Obscured Airfield."""

import math
import sys
from collections import defaultdict, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
INPUT = ROOT / "inputs" / "day06" / "puzzle_input.txt"

EXAMPLE = """\
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""


def parse(text: str) -> dict[int, set[int]]:
    adj: dict[int, set[int]] = defaultdict(set)
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        a, rest = line.split("-", 1)
        a = int(a)
        adj[a]  # ensure node exists
        for b in rest.split(","):
            b = b.strip()
            if b:
                b = int(b)
                adj[a].add(b)
                adj[b].add(a)
    return dict(adj)


def bfs(adj: dict[int, set[int]], start: int) -> dict[int, int]:
    dist = {start: 0}
    q = deque([start])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist


def layout(adj: dict[int, set[int]]) -> tuple[int, dict[int, tuple[int, int]]]:
    """Reconstruct (row, col) of every light, verifying it is a square grid."""
    n_nodes = len(adj)
    n = math.isqrt(n_nodes)
    assert n * n == n_nodes, f"{n_nodes} nodes is not a square"
    corners = [v for v, nb in adj.items() if len(nb) == 2]
    assert len(corners) == 4, f"expected 4 corners, got {len(corners)}"
    a = corners[0]
    da = bfs(adj, a)
    assert len(da) == n_nodes, "graph not connected"
    # adjacent corners are at distance n-1; the opposite one at 2(n-1)
    b = next(c for c in corners if da[c] == n - 1)
    db = bfs(adj, b)
    pos: dict[int, tuple[int, int]] = {}
    for v in adj:
        s = da[v] + db[v] - (n - 1)
        assert s % 2 == 0
        r = s // 2
        c = da[v] - r
        assert 0 <= r < n and 0 <= c < n
        pos[v] = (r, c)
    # verify: positions unique, and edges are exactly grid-neighbour pairs
    assert len(set(pos.values())) == n_nodes
    n_edges = 0
    for u, nb in adj.items():
        for v in nb:
            (r1, c1), (r2, c2) = pos[u], pos[v]
            assert abs(r1 - r2) + abs(c1 - c2) == 1, (u, v)
            n_edges += 1
    assert n_edges // 2 == 2 * n * (n - 1), "missing wires"
    return n, pos


def center_by_eccentricity(adj: dict[int, set[int]]) -> list[int]:
    ecc = {v: max(bfs(adj, v).values()) for v in adj}
    best = min(ecc.values())
    return sorted(v for v, e in ecc.items() if e == best)


def part1(text: str) -> int:
    adj = parse(text)
    n, pos = layout(adj)
    assert n % 2 == 1, "even grid has no single middle light"
    m = n // 2
    mid = next(v for v, p in pos.items() if p == (m, m))
    assert center_by_eccentricity(adj) == [mid]
    return mid


ORIENTATIONS = [  # all 8 signed permutation matrices (rotations and flips)
    ((a, 0), (0, b)) for a in (1, -1) for b in (1, -1)
] + [((0, a), (b, 0)) for a in (1, -1) for b in (1, -1)]


def apply(m, p):
    return (m[0][0] * p[0] + m[0][1] * p[1], m[1][0] * p[0] + m[1][1] * p[1])


def place(pos, anchors):
    """Find scale s>0, orientation D and shift t with s*D*pos[id] + t == anchors[id]."""
    from fractions import Fraction

    ids = list(anchors)
    fits = []
    for m in ORIENTATIONS:
        q = {i: apply(m, pos[i]) for i in ids}
        # scale from the first pair of anchors that differ
        s = None
        for i in ids[1:]:
            for k in (0, 1):
                d = q[i][k] - q[ids[0]][k]
                if d != 0:
                    s = Fraction(anchors[i][k] - anchors[ids[0]][k], d)
                    break
            if s is not None:
                break
        if s is None or s <= 0:
            continue
        t = tuple(anchors[ids[0]][k] - s * q[ids[0]][k] for k in (0, 1))
        if all(
            s * q[i][k] + t[k] == anchors[i][k] for i in ids for k in (0, 1)
        ):
            fits.append((s, m, t))
    assert len(fits) == 1, f"expected exactly one placement, got {fits}"
    s, m, t = fits[0]

    def where(v):
        p = apply(m, pos[v])
        return tuple(s * p[k] + t[k] for k in (0, 1))

    return s, where


def part2(text, anchors, target):
    adj = parse(text)
    _, pos = layout(adj)
    s, where = place(pos, anchors)
    x, y = where(target)
    assert x.denominator == 1 and y.denominator == 1
    return int(x), int(y), s


ANCHORS = {1: (47, 30), 2: (29, 59), 3: (56, 35)}


def main() -> None:
    assert part1(EXAMPLE) == 6, part1(EXAMPLE)
    print("example ok")
    text = INPUT.read_text() if len(sys.argv) < 2 else Path(sys.argv[1]).read_text()
    adj = parse(text)
    n, _ = layout(adj)
    print(f"grid {n}x{n}, {len(adj)} lights")
    print("Part 1:", part1(text))
    ex = part2(EXAMPLE, {1: (11, 20), 2: (10, 22), 3: (12, 20)}, 7)
    assert ex[:2] == (12, 22), ex
    print("example 2 ok")
    x, y, s = part2(text, ANCHORS, 2026)
    print(f"grid spacing {s}")
    print(f"Part 2: {x},{y}")


if __name__ == "__main__":
    main()
