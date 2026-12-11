"""Advent of Code 2026 day 10 part 2: broadcast mode."""
import heapq
import sys
import time
from collections import deque
from itertools import combinations
from math import prod
from pathlib import Path

from solution import EXAMPLE, ROOT, bfs, DIRS


def components(grid):
    seen = set()
    out = []
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch == "@" and (r, c) not in seen:
                reach = bfs(grid, (r, c))
                seen |= reach.keys()
                out.append(((r, c), reach))
    return out


def build_robots(grid):
    """Per robot: list of cells, move table [dir][idx] -> idx, start idx, goal idx set."""
    robots = []
    for start, reach in components(grid):
        cells = sorted(reach)
        index = {p: i for i, p in enumerate(cells)}
        moves = []
        for dr, dc in DIRS:
            row = []
            for (r, c) in cells:
                n = (r + dr, c + dc)
                row.append(index.get(n, index[(r, c)]))
            moves.append(row)
        robots_here = [p for p in cells if grid[p[0]][p[1]] == "@"]
        shelters = [index[p] for p in cells if grid[p[0]][p[1]] == "S"]
        assert len(robots_here) == 1 and len(shelters) == 1, (robots_here, shelters)
        robots.append((cells, moves, index[start], shelters[0]))
    return robots


def pair_table(a, b):
    """Exact min broadcast instructions to bring robots a, b to their shelters simultaneously."""
    na, nb = len(a[0]), len(b[0])
    rev = [[] for _ in range(na * nb)]
    for x in range(na):
        for y in range(nb):
            s = x * nb + y
            for d in range(4):
                t = a[1][d][x] * nb + b[1][d][y]
                if t != s:
                    rev[t].append(s)
    INF = 10**9
    dist = [INF] * (na * nb)
    g = a[3] * nb + b[3]
    dist[g] = 0
    q = deque([g])
    while q:
        s = q.popleft()
        for p in rev[s]:
            if dist[p] == INF:
                dist[p] = dist[s] + 1
                q.append(p)
    return dist


def solve_region(block, verbose=False):
    grid = block.splitlines()
    robots = build_robots(grid)
    n = len(robots)
    if n == 1:
        robots = robots + robots  # pair with itself; same answer
        n = 2
    sizes = [len(r[0]) for r in robots]
    pairs = [(i, j, sizes[j], pair_table(robots[i], robots[j])) for i, j in combinations(range(n), 2)]
    moves = [r[1] for r in robots]

    def h(st):
        return max(t[st[i] * nb + st[j]] for i, j, nb, t in pairs)

    start = tuple(r[2] for r in robots)
    goal = tuple(r[3] for r in robots)
    best = {start: 0}
    pq = [(h(start), 0, start)]
    expanded = 0
    while pq:
        f, g, st = heapq.heappop(pq)
        if best[st] < g:
            continue
        if st == goal:
            if verbose:
                print(f"  robots={n} expanded={expanded} seen={len(best)} -> {g}", flush=True)
            return g
        expanded += 1
        for d in range(4):
            mv = moves
            ns = tuple(mv[i][d][p] for i, p in enumerate(st))
            if ns == st:
                continue
            if g + 1 < best.get(ns, 10**18):
                best[ns] = g + 1
                hv = h(ns)
                if hv < 10**9:
                    heapq.heappush(pq, (g + 1 + hv, g + 1, ns))
    raise ValueError("unsolvable")


def part2(text, verbose=False):
    vals = []
    for b in text.strip().split("\n\n"):
        t = time.time()
        vals.append(solve_region(b, verbose))
        if verbose:
            print(f"  region value {vals[-1]} in {time.time() - t:.1f}s", flush=True)
    return vals, prod(vals)


def main():
    ex, p = part2(EXAMPLE)
    print("example regions:", ex, "product:", p)
    assert ex == [21, 16, 34], ex
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "inputs/day10/puzzle_input.txt"
    vals, p = part2(path.read_text(), verbose=True)
    print("regions:", vals)
    print("Part 2:", p)


if __name__ == "__main__":
    main()
