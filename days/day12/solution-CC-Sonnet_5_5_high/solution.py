"""AoC 2026 day 12: Unfathomable Workshop.

Hierarchical shortest path.  A composite (room expanded k times) is reduced to
its live boundary ports and the shortest distances between them.  A level-k
composite is assembled from the level-(k-1) reductions of its 19x19 (or NxN)
template, joined by unit steps between facing ports, and reduced again.
"""
import heapq
import re
import sys
from collections import deque
from pathlib import Path

SIDES = "LRUD"


def parse(text):
    parts = re.split(r'Room "(.)":\n', text)
    rooms = {}
    for i in range(1, len(parts), 2):
        body = parts[i + 1].strip().split("\n\n")
        rooms[parts[i]] = (body[0].split("\n"), body[1].split("\n"))
    return rooms


def base_composite(m):
    """Reduce a mundane room: 4 door ports, BFS distances between them."""
    n = len(m)
    c = next(j for j in range(n) if m[0][j] == ".")
    cell = {"L": (c, 0), "R": (c, n - 1), "U": (0, c), "D": (n - 1, c)}
    ports = []  # (side, pos)
    dist = {}
    for a, start in cell.items():
        seen = {start: 0}
        q = deque([start])
        while q:
            y, x = q.popleft()
            for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= ny < n and 0 <= nx < n and m[ny][nx] == "." and (ny, nx) not in seen:
                    seen[(ny, nx)] = seen[(y, x)] + 1
                    q.append((ny, nx))
        for b, target in cell.items():
            if b != a and target in seen:
                dist.setdefault((a, 0), {})[(b, 0)] = seen[target]
    return reduce_ports(dist)


def reduce_ports(dist):
    """dist: {port: {port: d}} -> composite = (ports set, dist) with live ports only."""
    live = {p for p in dist if dist[p]}
    return {p: {q: d for q, d in dist[p].items()} for p in live}


def build(template, comp, size):
    """Assemble a composite from `template` (grid of type names) and the
    previous level reductions `comp` {type: {port: {port: d}}}."""
    n = len(template)
    # node = (i, j, side, pos)
    adj = {}

    def add(u, v, w):
        adj.setdefault(u, []).append((v, w))

    for i in range(n):
        for j in range(n):
            sub = comp[template[i][j]]
            for p, row in sub.items():
                u = (i, j, p[0], p[1])
                for q, d in row.items():
                    add(u, (i, j, q[0], q[1]), d)
                s, pos = p
                if s == "R" and j + 1 < n and ("L", pos) in comp[template[i][j + 1]]:
                    add(u, (i, j + 1, "L", pos), 1)
                elif s == "L" and j > 0 and ("R", pos) in comp[template[i][j - 1]]:
                    add(u, (i, j - 1, "R", pos), 1)
                elif s == "D" and i + 1 < n and ("U", pos) in comp[template[i + 1][j]]:
                    add(u, (i + 1, j, "U", pos), 1)
                elif s == "U" and i > 0 and ("D", pos) in comp[template[i - 1][j]]:
                    add(u, (i - 1, j, "D", pos), 1)

    # boundary ports of the new composite
    bnd = {}
    for u in adj:
        i, j, s, pos = u
        if (s == "L" and j == 0) or (s == "R" and j == n - 1) or (s == "U" and i == 0) or (s == "D" and i == n - 1):
            off = (i if s in "LR" else j) * size + pos
            bnd[u] = (s, off)
    # also boundary ports which have no outgoing edges can't be live; skip
    result = {}
    for src, sp in bnd.items():
        dist = {src: 0}
        pq = [(0, src)]
        while pq:
            d, u = heapq.heappop(pq)
            if d > dist[u]:
                continue
            for v, w in adj.get(u, ()):
                nd = d + w
                if nd < dist.get(v, 1 << 60):
                    dist[v] = nd
                    heapq.heappush(pq, (nd, v))
        row = {bnd[v]: d for v, d in dist.items() if v in bnd and v != src}
        if row:
            result[sp] = row
    return result


def solve(rooms, root, expansions):
    comp = {n: base_composite(m) for n, (r, m) in rooms.items()}
    size = 1
    for _ in range(expansions + 1):
        comp = {n: build(r, comp, size) for n, (r, m) in rooms.items()}
        size *= len(next(iter(rooms.values()))[0])
    best = None
    for (s, _), row in comp[root].items():
        if s != "L":
            continue
        for (t, _), d in row.items():
            if t == "R" and (best is None or d < best):
                best = d
    return best


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3] / "inputs/day12/puzzle_input.txt"
    root = sys.argv[2] if len(sys.argv) > 2 else "T"
    exps = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    print(solve(parse(path.read_text()), root, exps))


if __name__ == "__main__":
    main()
