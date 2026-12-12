"""AoC 2026 day 12 part 1: shortest left-to-right path through a recursively expanded workshop.

Each block (room type X expanded k levels) is summarized by its "active" boundary ports
(door cells on the block's outer wall that connect to at least one other boundary port)
and the exact shortest distances between them inside the block. A level-k block is a
19x19 grid of level-(k-1) blocks; we build a graph from the children's summaries plus
1-step crossings between facing doors, and run Dijkstra from every boundary port.
"""
import heapq
import re
import sys
from collections import deque
from pathlib import Path

SIDES = "TRBL"  # top, right, bottom, left
OPP = {"T": "B", "B": "T", "L": "R", "R": "L"}


def parse(text):
    blocks = re.split(r'Room "(.)":\n', text)
    rooms = {}
    for i in range(1, len(blocks), 2):
        name = blocks[i]
        parts = [p for p in blocks[i + 1].strip("\n").split("\n\n") if p.strip()]
        rec = parts[0].strip().split("\n")
        mun = parts[1].strip().split("\n")
        rooms[name] = (rec, mun)
    return rooms


def room_summary(mun):
    """Level 0: door cells on the room's walls and BFS distances between them."""
    n = len(mun)
    ports = []
    for c in range(n):
        if mun[0][c] == ".":
            ports.append((("T", c), (0, c)))
        if mun[n - 1][c] == ".":
            ports.append((("B", c), (n - 1, c)))
    for r in range(n):
        if mun[r][n - 1] == ".":
            ports.append((("R", r), (r, n - 1)))
        if mun[r][0] == ".":
            ports.append((("L", r), (r, 0)))
    dist = {}
    for pid, (sr, sc) in ports:
        d = {(sr, sc): 0}
        q = deque([(sr, sc)])
        while q:
            r, c = q.popleft()
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n and mun[nr][nc] == "." and (nr, nc) not in d:
                    d[(nr, nc)] = d[(r, c)] + 1
                    q.append((nr, nc))
        for qid, cell in ports:
            if qid != pid and cell in d:
                dist[(pid, qid)] = d[cell]
    return prune(dist)


def prune(dist):
    """Keep only ports connected to some other port. Summary = {port: {port: dist}}."""
    adj = {}
    for (a, b), w in dist.items():
        adj.setdefault(a, {})[b] = w
    return adj


def combine(template, child, child_span):
    """Build summary of a block whose layout is `template` (grid of names), with
    child summaries `child[name]` each spanning `child_span` door indices per side."""
    g = len(template)
    adj = {}  # node = (r, c, (side, idx)) -> list of (node, w)

    def add(a, b, w):
        adj.setdefault(a, []).append((b, w))

    for r in range(g):
        for c in range(g):
            summ = child[template[r][c]]
            for p, nbrs in summ.items():
                for q, w in nbrs.items():
                    add((r, c, p), (r, c, q), w)
                side, idx = p
                # crossing to the neighbouring child through facing door
                if side == "R" and c + 1 < g:
                    other = (OPP[side], idx)
                    if other in child[template[r][c + 1]]:
                        add((r, c, p), (r, c + 1, other), 1)
                        add((r, c + 1, other), (r, c, p), 1)
                if side == "B" and r + 1 < g:
                    other = (OPP[side], idx)
                    if other in child[template[r + 1][c]]:
                        add((r, c, p), (r + 1, c, other), 1)
                        add((r + 1, c, other), (r, c, p), 1)

    # boundary ports of the combined block
    boundary = {}
    for r in range(g):
        for c in range(g):
            summ = child[template[r][c]]
            for p in summ:
                side, idx = p
                if side == "T" and r == 0:
                    boundary[(r, c, p)] = ("T", c * child_span + idx)
                elif side == "B" and r == g - 1:
                    boundary[(r, c, p)] = ("B", c * child_span + idx)
                elif side == "L" and c == 0:
                    boundary[(r, c, p)] = ("L", r * child_span + idx)
                elif side == "R" and c == g - 1:
                    boundary[(r, c, p)] = ("R", r * child_span + idx)

    dist = {}
    for src, sid in boundary.items():
        d = {src: 0}
        pq = [(0, src)]
        while pq:
            du, u = heapq.heappop(pq)
            if du > d[u]:
                continue
            for v, w in adj.get(u, ()):
                nd = du + w
                if nd < d.get(v, float("inf")):
                    d[v] = nd
                    heapq.heappush(pq, (nd, v))
        for dst, did in boundary.items():
            if dst != src and dst in d:
                dist[(sid, did)] = d[dst]
    return prune(dist)


def solve(text, expansions, start="T", verbose=False):
    rooms = parse(text)
    size = len(rooms[start][1])
    g = len(rooms[start][0])
    level = {name: room_summary(mun) for name, (rec, mun) in rooms.items()}
    span = size
    # level k summary for every type; full map = level (expansions + 1) of `start`
    for k in range(1, expansions + 2):
        level = {name: combine(rec, level, span) for name, (rec, mun) in rooms.items()}
        span *= g
        if verbose:
            mx = max(len(s) for s in level.values())
            print(f"level {k}: max active ports {mx}", file=sys.stderr)
    top = level[start]
    best = None
    for p, nbrs in top.items():
        if p[0] != "L":
            continue
        for q, w in nbrs.items():
            if q[0] == "R" and (best is None or w < best):
                best = w
    return best


EXAMPLE = Path(__file__).with_name("example.txt")

if __name__ == "__main__":
    ex = EXAMPLE.read_text()
    print("example, 0 expansions:", solve(ex, 0), "(expected 40)")
    print("example, 8 expansions:", solve(ex, 8), "(expected 19472200)")
    path = Path(__file__).resolve().parents[3] / "inputs" / "day12" / "puzzle_input.txt"
    print("part 1:", solve(path.read_text(), 8, verbose=True))
