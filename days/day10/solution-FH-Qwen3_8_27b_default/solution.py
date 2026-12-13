"""Day 10 - Part Two: broadcast mode.

A single instruction word is broadcast to every robot in a group; each robot
follows it within its own (disconnected) component of the maze, moving only if
the tile it aims at is open, else staying put. We need the shortest word that
ends with every robot on its own shelter.

Each region's open tiles split into connected components; in this puzzle every
component contains exactly one robot and one shelter, so components are independent
except for sharing the same word. The answer is the length of the shortest word
accepted simultaneously by all components' navigation automata -- a shortest
common word, found by A* over the product of the per-component position automata
with the admissible heuristic h = max over robots of their remaining distance to
their own shelter.
"""
from collections import deque
import heapq

MOVES = {'U': (-1, 0), 'D': (1, 0), 'L': (0, -1), 'R': (0, 1)}


def components(grid):
    H, W = len(grid), len(grid[0])
    seen = set()
    comps = []
    for r in range(H):
        for c in range(W):
            if grid[r][c] != '#' and (r, c) not in seen:
                comp = set()
                q = deque([(r, c)])
                seen.add((r, c))
                while q:
                    x, y = q.popleft()
                    comp.add((x, y))
                    for dr, dc in MOVES.values():
                        nx, ny = x + dr, y + dc
                        if 0 <= nx < H and 0 <= ny < W and grid[nx][ny] != '#' and (nx, ny) not in seen:
                            seen.add((nx, ny))
                            q.append((nx, ny))
                comps.append(comp)
    return comps


def build(grid, robots, shelters):
    per = []
    for comp in components(grid):
        rb = [t for t in robots if t in comp][0]
        sh = [t for t in shelters if t in comp][0]
        cells = list(comp)
        idx = {c: i for i, c in enumerate(cells)}
        n = len(cells)
        start, goal = idx[rb], idx[sh]
        dist = [None] * n
        q = deque([goal]); dist[goal] = 0
        while q:
            u = q.popleft()
            for dr, dc in MOVES.values():
                v = idx.get((cells[u][0] + dr, cells[u][1] + dc))
                if v is not None and dist[v] is None:
                    dist[v] = dist[u] + 1
                    q.append(v)
        trans = [[0] * 4 for _ in range(n)]
        for u in range(n):
            r, c = cells[u]
            for d, (dr, dc) in enumerate(MOVES.values()):
                nxt = idx.get((r + dr, c + dc))
                trans[u][d] = nxt if nxt is not None else u
        per.append((start, goal, dist, trans))
    return per


def solve(grid, robots, shelters):
    per = build(grid, robots, shelters)
    K = len(per)
    start = tuple(p[0] for p in per)

    def h(s):
        m = 0
        for i in range(K):
            if per[i][2][s[i]] > m:
                m = per[i][2][s[i]]
        return m

    bestg = {start: 0}
    pq = [(h(start), 0, start)]
    while pq:
        f, g, s = heapq.heappop(pq)
        if g > bestg.get(s, 10**18):
            continue
        if all(s[i] == per[i][1] for i in range(K)):
            return g
        for d in range(4):
            ns = tuple(per[i][3][s[i]][d] for i in range(K))
            ng = g + 1
            if ng < bestg.get(ns, 10**18):
                bestg[ns] = ng
                heapq.heappush(pq, (ng + h(ns), ng, ns))
    raise RuntimeError("no solution")


def main():
    text = open('inputs/day10/puzzle_input.txt').read()
    regions = [r for r in text.split('\n\n') if r.strip()]
    product = 1
    for rg in regions:
        lines = [l for l in rg.split('\n') if l != '']
        H, W = len(lines), max(len(l) for l in lines)
        grid = [list(l.ljust(W)) for l in lines]
        robots = [(r, c) for r in range(H) for c in range(W) if grid[r][c] == '@']
        shelters = [(r, c) for r in range(H) for c in range(W) if grid[r][c] == 'S']
        ans = solve(grid, robots, shelters)
        print(f"region: {ans}")
        product *= ans
    print("product:", product)


if __name__ == '__main__':
    main()
