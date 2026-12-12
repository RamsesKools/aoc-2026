import heapq
import re
import sys
from collections import deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent
INPUT = ROOT / "inputs" / "day12" / "puzzle_input.txt"
N_SIDES = 4  # N, E, S, W
INF = float("inf")


def parse(text):
    rooms = {}
    for block in text.strip().split("Room ")[1:]:
        lines = block.split("\n")
        name = re.match(r'"(.)"', lines[0]).group(1)
        rest = [l for l in lines[1:] if l.strip()]
        size = len(rest) // 2
        rooms[name] = (rest[:size], rest[size:])
    return rooms


def center_ports(n):
    m = n // 2
    return [(0, m), (m, n - 1), (n - 1, m), (m, 0)]  # N, E, S, W


def mundane_matrix(shape):
    n = len(shape)
    ports = center_ports(n)
    dist = [[INF] * N_SIDES for _ in range(N_SIDES)]
    for a, (sr, sc) in enumerate(ports):
        d = {(sr, sc): 0}
        q = deque([(sr, sc)])
        while q:
            r, c = q.popleft()
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n and shape[nr][nc] == "." and (nr, nc) not in d:
                    d[(nr, nc)] = d[(r, c)] + 1
                    q.append((nr, nc))
        for b, (tr, tc) in enumerate(ports):
            if (tr, tc) in d:
                dist[a][b] = d[(tr, tc)]
    return dist


def compose(template, child_mats, n):
    """Port-to-port distances (4x4) for a block whose n x n children are given by template."""
    m = n // 2
    # node index: ((r*n)+c)*4 + side
    def nid(r, c, s):
        return (r * n + c) * N_SIDES + s

    adj = [[] for _ in range(n * n * N_SIDES)]
    for r in range(n):
        for c in range(n):
            mat = child_mats[template[r][c]]
            for a in range(N_SIDES):
                for b in range(N_SIDES):
                    if a != b and mat[a][b] < INF:
                        adj[nid(r, c, a)].append((nid(r, c, b), mat[a][b]))
            if c + 1 < n:
                adj[nid(r, c, 1)].append((nid(r, c + 1, 3), 1))
                adj[nid(r, c + 1, 3)].append((nid(r, c, 1), 1))
            if r + 1 < n:
                adj[nid(r, c, 2)].append((nid(r + 1, c, 0), 1))
                adj[nid(r + 1, c, 0)].append((nid(r, c, 2), 1))

    # outer block ports: centre of each side maps to a child's centre port
    outer = [nid(0, m, 0), nid(m, n - 1, 1), nid(n - 1, m, 2), nid(m, 0, 3)]
    out = [[INF] * N_SIDES for _ in range(N_SIDES)]
    for a, src in enumerate(outer):
        dist = {src: 0}
        pq = [(0, src)]
        while pq:
            d, u = heapq.heappop(pq)
            if d > dist.get(u, INF):
                continue
            for v, w in adj[u]:
                nd = d + w
                if nd < dist.get(v, INF):
                    dist[v] = nd
                    heapq.heappush(pq, (nd, v))
        for b, dst in enumerate(outer):
            if dst in dist:
                out[a][b] = dist[dst]
    return out


def solve(rooms, levels, start="T"):
    n = len(rooms[start][1])
    mats = {name: mundane_matrix(shape) for name, (_, shape) in rooms.items()}
    for _ in range(levels):
        mats = {name: compose(rooms[name][0], mats, n) for name in rooms}
    # start on west centre, end on east centre
    return mats[start][3][1]


def main():
    text = INPUT.read_text()
    rooms = parse(text)
    print(solve(rooms, 9, "T"))


if __name__ == "__main__":
    main()
