"""Day 12: Unfathomable Workshop.

Approach: the fully expanded map is a hierarchy of blocks. A block of level j
is an N x N grid of level j-1 blocks. Each mundane room has exactly one door
at the centre of every side, so neighbouring blocks connect port-to-port with
a step of 1.

For every room type we keep only the *connected* port pairs of its block
(port pair -> shortest distance inside the block). Most ports are dead ends,
so these sparse tables stay tiny even though the number of ports per side
grows as N**j. Level j is built from level j-1 by running Dijkstra over the
N x N sub-blocks. The top map is the template T deployed recursively 8 times
(level 9) and then mundane, so the answer is read off level 9.
"""

import heapq
import sys
from collections import deque
from pathlib import Path

INF = float("inf")
ROOT = Path(__file__).resolve().parents[3]
INPUT = ROOT / "inputs" / "day12" / "puzzle_input.txt"

U, D, L, R = 0, 1, 2, 3  # side indices


def parse(text):
    """Return {name: (recursive_template, mundane_shape)} with lists of strings."""
    rooms = {}
    for block in text.strip().split("\n\n\n"):
        lines = block.strip("\n").split("\n")
        name = lines[0].split('"')[1]
        rest = [ln for ln in lines[1:] if ln.strip() != ""]
        half = len(rest) // 2
        rooms[name] = (rest[:half], rest[half:])
    return rooms


def mundane_ports(shape):
    """Shortest distances between the four doors of one mundane room (within it)."""
    n = len(shape)
    c = n // 2
    doors = [(0, c), (n - 1, c), (c, 0), (c, n - 1)]
    table = {}
    for i, src in enumerate(doors):
        dist = {src: 0}
        q = deque([src])
        while q:
            r, col = q.popleft()
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, col + dc
                if 0 <= nr < n and 0 <= nc < n and shape[nr][nc] == "." and (nr, nc) not in dist:
                    dist[(nr, nc)] = dist[(r, col)] + 1
                    q.append((nr, nc))
        for j, t in enumerate(doors):
            if j != i and t in dist:
                table.setdefault(i, {})[j] = dist[t]
    return table


def next_level(template, prev, per_side_prev, n):
    """Build the port table of a block made of n x n blocks of the previous level.

    template: n x n room names; prev: name -> port table of the previous level.
    Ports of a block are indexed side * P + k, with P = n * per_side_prev.
    """
    pp = per_side_prev
    p = n * pp

    def split(a):
        return a // pp, a % pp

    # Nodes are (row, col, port) for connected sub-block ports only.
    nodes = {}
    adj = {}
    for r in range(n):
        for c in range(n):
            for a, row in prev[template[r][c]].items():
                nodes[(r, c, a)] = True
                adj.setdefault((r, c, a), []).extend(((r, c, b), d) for b, d in row.items())

    for node in list(nodes):
        r, c, a = node
        side, s = split(a)
        if side == R and c < n - 1:
            nb = (r, c + 1, 2 * pp + s)
        elif side == L and c > 0:
            nb = (r, c - 1, 3 * pp + s)
        elif side == D and r < n - 1:
            nb = (r + 1, c, s)
        elif side == U and r > 0:
            nb = (r - 1, c, pp + s)
        else:
            continue
        if nb in nodes:
            adj[node].append((nb, 1))

    def ext_index(node):
        r, c, a = node
        side, s = split(a)
        if side == U and r == 0:
            return c * pp + s
        if side == D and r == n - 1:
            return p + c * pp + s
        if side == L and c == 0:
            return 2 * p + r * pp + s
        if side == R and c == n - 1:
            return 3 * p + r * pp + s
        return None

    ext = {}
    for node in nodes:
        e = ext_index(node)
        if e is not None:
            ext[node] = e

    table = {}
    for src, e_src in ext.items():
        dist = {src: 0}
        pq = [(0, src)]
        found = {}
        while pq:
            d, u = heapq.heappop(pq)
            if d > dist[u]:
                continue
            if u in ext and u != src:
                found[ext[u]] = d
            for v, w in adj.get(u, ()):
                nd = d + w
                if nd < dist.get(v, INF):
                    dist[v] = nd
                    heapq.heappush(pq, (nd, v))
        if found:
            table[e_src] = found
    return table, p


def shortest_left_to_right(table, p):
    best = INF
    for a in range(2 * p, 3 * p):
        for b, d in table.get(a, {}).items():
            if 3 * p <= b < 4 * p:
                best = min(best, d)
    return best


def solve(text, expansions):
    """Start with the template T, expand recursively `expansions` times, then go mundane."""
    rooms = parse(text)
    templates = {k: v[0] for k, v in rooms.items()}
    shapes = {k: v[1] for k, v in rooms.items()}
    n = len(templates["T"])

    prev = {name: mundane_ports(shape) for name, shape in shapes.items()}
    prev_per_side = 1  # one door per side on a mundane room
    # Level 1 is the template T in mundane mode; each expansion adds one level.
    for _ in range(expansions + 1):
        table = {}
        per_side = prev_per_side
        for name in templates:
            table[name], per_side = next_level(
                [list(row) for row in templates[name]], prev, prev_per_side, n
            )
        prev = table
        prev_per_side = per_side
    return shortest_left_to_right(prev["T"], prev_per_side)


def main():
    text = INPUT.read_text()
    print(solve(text, 8))


if __name__ == "__main__":
    main()
