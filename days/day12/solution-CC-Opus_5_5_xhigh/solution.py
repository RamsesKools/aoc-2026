"""Advent of Code 2026, day 12: Unfathomable Workshop.

Every mundane room has exactly one door in the middle of each side. A macro
room of level k is the recursive diagram of a room with every name replaced by
the level k-1 macro room of that name (level 0 is the mundane room itself).
The final map is the level (expansions + 1) macro room of the start room.

Hierarchical idea: a level-k macro room has many openings per side, but only
the middle one of each side ("center door") is ever connected to another
opening. We verify that at every level (see `build_level`), so each macro room
can be collapsed into a 4x4 distance matrix between its center doors, exactly
like a mundane room. A pocket behind a non-center opening contains no other
opening, so no shortest path between two openings ever goes there.
"""

import heapq
import re
import sys
from collections import deque
from pathlib import Path

DIRS = "NESW"
INF = None  # disconnected


def parse(text):
    rooms = {}
    parts = re.split(r'Room "(.)":', text)
    for i in range(1, len(parts), 2):
        name = parts[i]
        lines = [line.strip() for line in parts[i + 1].splitlines() if line.strip()]
        half = len(lines) // 2
        rooms[name] = (lines[:half], lines[half:])
    return rooms


def mundane_matrix(grid):
    """4x4 door distance matrix of a mundane room (None = unreachable)."""
    n = len(grid)
    c = n // 2
    for r in range(n):
        assert len(grid[r]) == n
    # Exactly one opening per side, in the middle.
    assert [i for i in range(n) if grid[0][i] == "."] == [c]
    assert [i for i in range(n) if grid[n - 1][i] == "."] == [c]
    assert [i for i in range(n) if grid[i][0] == "."] == [c]
    assert [i for i in range(n) if grid[i][n - 1] == "."] == [c]
    doors = {"N": (0, c), "E": (c, n - 1), "S": (n - 1, c), "W": (c, 0)}
    mat = []
    for a in DIRS:
        dist = {doors[a]: 0}
        q = deque([doors[a]])
        while q:
            r, cc = q.popleft()
            for dr, dc in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                nr, nc = r + dr, cc + dc
                if 0 <= nr < n and 0 <= nc < n and grid[nr][nc] == "." and (nr, nc) not in dist:
                    dist[(nr, nc)] = dist[(r, cc)] + 1
                    q.append((nr, nc))
        mat.append([dist.get(doors[b]) for b in DIRS])
    return mat


def abstract_graph(diagram, mats):
    """Graph over the 4 center doors of every sub-room of a recursive diagram.

    Node id: (row * m + col) * 4 + dir_index. Internal edges come from the
    sub-room's distance matrix, crossing to a neighbour costs 1 step.
    """
    m = len(diagram)
    adj = [[] for _ in range(m * m * 4)]
    for r in range(m):
        assert len(diagram[r]) == m
        for c in range(m):
            base = (r * m + c) * 4
            mat = mats[diagram[r][c]]
            for a in range(4):
                for b in range(4):
                    if a != b and mat[a][b] is not None:
                        adj[base + a].append((base + b, mat[a][b]))
            if c + 1 < m:  # E of (r,c) <-> W of (r,c+1)
                u, v = base + 1, (r * m + c + 1) * 4 + 3
                adj[u].append((v, 1))
                adj[v].append((u, 1))
            if r + 1 < m:  # S of (r,c) <-> N of (r+1,c)
                u, v = base + 2, ((r + 1) * m + c) * 4 + 0
                adj[u].append((v, 1))
                adj[v].append((u, 1))
    return adj


def boundary_nodes(m):
    """Boundary door nodes per side, as lists ordered along the side."""
    return {
        "N": [(0 * m + c) * 4 + 0 for c in range(m)],
        "E": [(r * m + m - 1) * 4 + 1 for r in range(m)],
        "S": [((m - 1) * m + c) * 4 + 2 for c in range(m)],
        "W": [(r * m + 0) * 4 + 3 for r in range(m)],
    }


def dijkstra(adj, src):
    dist = {src: 0}
    pq = [(0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if d != dist[u]:
            continue
        for v, w in adj[u]:
            nd = d + w
            if v not in dist or nd < dist[v]:
                dist[v] = nd
                heapq.heappush(pq, (nd, v))
    return dist


def build_level(rooms, mats):
    """Collapse every room's recursive diagram (sub-rooms given by `mats`)."""
    new = {}
    for name, (diagram, _) in rooms.items():
        m = len(diagram)
        assert m % 2 == 1
        adj = abstract_graph(diagram, mats)
        sides = boundary_nodes(m)
        center = {d: sides[d][m // 2] for d in DIRS}
        all_boundary = {node for d in DIRS for node in sides[d]}
        # Check: no non-center opening reaches any other opening.
        comp = [-1] * len(adj)
        for s in range(len(adj)):
            if comp[s] != -1:
                continue
            comp[s] = s
            stack = [s]
            while stack:
                u = stack.pop()
                for v, _ in adj[u]:
                    if comp[v] == -1:
                        comp[v] = s
                        stack.append(v)
        count = {}
        for node in all_boundary:
            count[comp[node]] = count.get(comp[node], 0) + 1
        centers = set(center.values())
        for node in all_boundary - centers:
            if count[comp[node]] != 1:
                raise AssertionError(f"room {name}: non-center opening is connected")
        mat = []
        for a in DIRS:
            dist = dijkstra(adj, center[a])
            mat.append([dist.get(center[b]) for b in DIRS])
        new[name] = mat
    return new


def macro_matrices(rooms, levels):
    """Distance matrices of the level-`levels` macro rooms."""
    mats = {name: mundane_matrix(mun) for name, (_, mun) in rooms.items()}
    for _ in range(levels):
        mats = build_level(rooms, mats)
    return mats


def solve(text, start="T", expansions=8):
    rooms = parse(text)
    mats = macro_matrices(rooms, expansions + 1)
    # Openings in the leftmost / rightmost column are the W / E openings of the
    # top macro room; only the center ones connect to anything.
    return mats[start][DIRS.index("W")][DIRS.index("E")]


def main():
    root = Path(__file__).resolve().parents[3]
    path = sys.argv[1] if len(sys.argv) > 1 else root / "inputs" / "day12" / "puzzle_input.txt"
    text = Path(path).read_text()
    print("Part 1:", solve(text))


if __name__ == "__main__":
    main()
