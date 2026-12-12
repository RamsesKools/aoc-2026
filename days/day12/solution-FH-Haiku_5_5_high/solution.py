"""AoC 2026 day 12: Unfathomable Workshop.

Rooms are hierarchical: a recursive template of size n whose cells are rooms.
Each mundane room has 4 doors (middle of each side) and an internal shape.
For each room we compute a 4x4 matrix of shortest door-to-door distances
inside the room. Recursive expansion composes these matrices: the block of a
template at depth j is computed by Dijkstra over its n x n cells, where each
cell contributes its depth-(j-1) door matrix and moving to a neighbour costs 1.
The final answer is the shortest path over the top template, entering through
the left column and leaving through the right column.
"""
import heapq
import re
import sys
from collections import deque
from pathlib import Path

INF = float("inf")
DIRS = {0: (-1, 0), 1: (0, 1), 2: (1, 0), 3: (0, -1)}  # side -> (di, dj); 0=T 1=R 2=B 3=L


def parse(text):
    lines = text.split("\n")
    rooms = {}
    i = 0
    while i < len(lines):
        m = re.match(r'Room "(.)":', lines[i])
        if not m:
            i += 1
            continue
        name = m.group(1)
        i += 1
        tmpl, shape = [], []
        while len(tmpl) == 0 or (i < len(lines) and lines[i].strip() != ""):
            if lines[i].strip() == "":
                i += 1
                continue
            tmpl.append(lines[i].strip())
            i += 1
        while i < len(lines) and lines[i].strip() == "":
            i += 1
        while i < len(lines) and lines[i].strip() != "":
            shape.append(lines[i].strip())
            i += 1
        rooms[name] = (tmpl, shape)
    return rooms


def shape_matrix(shape):
    """4x4 door-to-door distances inside a mundane room (sides T,R,B,L)."""
    n = len(shape)
    mid = n // 2
    doors = {0: (0, mid), 1: (mid, n - 1), 2: (n - 1, mid), 3: (mid, 0)}
    mat = [[None] * 4 for _ in range(4)]
    for a, pa in doors.items():
        dist = {pa: 0}
        q = deque([pa])
        while q:
            r, c = q.popleft()
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                rr, cc = r + dr, c + dc
                if 0 <= rr < n and 0 <= cc < n and shape[rr][cc] == "." and (rr, cc) not in dist:
                    dist[(rr, cc)] = dist[(r, c)] + 1
                    q.append((rr, cc))
        for b, pb in doors.items():
            mat[a][b] = dist.get(pb)
    return mat


def _dijkstra(n, child, sources, is_exit):
    """Shortest paths over states (row, col, entry_side) within an n x n block.

    Returns dict (row, col, exit_side) -> cost of leaving the block there.
    """
    pq = []
    for (i, k, s) in sources:
        heapq.heappush(pq, (0, (i, k, s)))
    seen = {}
    out = {}
    while pq:
        d, (i, k, s) = heapq.heappop(pq)
        if seen.get((i, k, s), INF) <= d:
            continue
        seen[(i, k, s)] = d
        C = child(i, k)
        for b in range(4):
            if b == s or C[s][b] is None:
                continue
            d2 = d + C[s][b]
            di, dj = DIRS[b]
            ni, nk = i + di, k + dj
            if 0 <= ni < n and 0 <= nk < n:
                nxt = (ni, nk, (b + 2) % 4)
                if d2 + 1 < seen.get(nxt, INF):
                    heapq.heappush(pq, (d2 + 1, nxt))
            elif is_exit(i, k, b):
                key = (i, k, b)
                if d2 < out.get(key, INF):
                    out[key] = d2
    return out


def block_matrix(template, child_of_char):
    """4x4 door matrix of a block whose cells are given by child_of_char."""
    n = len(template)
    mid = n // 2
    starts = {0: (0, mid), 1: (mid, n - 1), 2: (n - 1, mid), 3: (mid, 0)}
    exits = {
        0: lambda i, k: i == 0 and k == mid,
        1: lambda i, k: k == n - 1 and i == mid,
        2: lambda i, k: i == n - 1 and k == mid,
        3: lambda i, k: k == 0 and i == mid,
    }
    res = [[None] * 4 for _ in range(4)]
    for a, (si, sk) in starts.items():
        out = _dijkstra(
            n,
            lambda i, k: child_of_char(template[i][k]),
            [(si, sk, a)],
            lambda i, k, b: b in exits and exits[b](i, k),
        )
        for (ii, kk, b), v in out.items():
            if res[a][b] is None or v < res[a][b]:
                res[a][b] = v
    return res


def solve(text, expansions):
    rooms = parse(text)
    top = rooms["T"][0]
    leaf = {c: shape_matrix(shape) for c, (_, shape) in rooms.items()}
    # cur[c] = door matrix of one room of kind c after `level` recursive expansions
    # (level 0 = mundane room). A recursive expansion of a room of kind c is the
    # block of its template with children cur[.] from the previous level.
    cur = leaf
    for _ in range(expansions):
        prev = cur
        cur = {c: block_matrix(tmpl, (lambda p: lambda u: p[u])(prev)) for c, (tmpl, _) in rooms.items()}
    # The final map is the top template T whose cells are cur[.] (mundane deployment).
    n = len(top)
    src = [(i, 0, 3) for i in range(n)]
    out = _dijkstra(n, lambda i, k: cur[top[i][k]], src, lambda i, k, b: b == 1 and k == n - 1)
    return min(out.values())


def main():
    if len(sys.argv) > 1:
        text = Path(sys.argv[1]).read_text()
        expansions = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    else:
        base = Path(__file__).resolve().parents[3]
        text = (base / "inputs" / "day12" / "puzzle_input.txt").read_text()
        expansions = 8
    print(solve(text, expansions))


if __name__ == "__main__":
    main()
