"""Day 10 Part Two: broadcast mode, faster search.

State = frozenset of robot cell indices. Each instruction moves every robot
that can move (target is path/shelter and free before the instruction).
A* search with an admissible heuristic: each instruction moves a robot at most
one step, so the largest remaining distance of any robot to its nearest shelter
is a lower bound on the instructions still needed.
"""

import heapq
import sys
import time
from collections import deque
from pathlib import Path

from solution import EXAMPLE, parse_regions


def build(grid):
    cells = {}
    for r, line in enumerate(grid):
        for c, ch in enumerate(line):
            if ch in ".S@":
                cells[(r, c)] = len(cells)
    coords = list(cells)
    n = len(coords)
    move = [[-1] * 4 for _ in range(n)]
    dirs = ((-1, 0), (1, 0), (0, -1), (0, 1))
    for (r, c), i in cells.items():
        for d, (dr, dc) in enumerate(dirs):
            move[i][d] = cells.get((r + dr, c + dc), -1)
    robots = frozenset(i for (r, c), i in cells.items() if grid[r][c] == "@")
    shelters = frozenset(i for (r, c), i in cells.items() if grid[r][c] == "S")
    return n, move, robots, shelters


def heuristic_table(n, move, shelters):
    """Distance from every cell to nearest shelter (multi-source BFS)."""
    dist = [-1] * n
    q = deque()
    for s in shelters:
        dist[s] = 0
        q.append(s)
    # reverse edges: moves are symmetric in this grid
    while q:
        u = q.popleft()
        for v in move[u]:
            if v >= 0 and dist[v] < 0:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist


def broadcast_cost(grid):
    n, move, robots, shelters = build(grid)
    if robots == shelters:
        return 0
    h = heuristic_table(n, move, shelters)
    if any(h[r] < 0 for r in robots):
        raise ValueError("unreachable shelter")

    def hval(state):
        return max(h[r] for r in state)

    start = robots
    best_g = {start: 0}
    counter = 0
    heap = [(hval(start), 0, counter, start)]
    while heap:
        f, g, _, state = heapq.heappop(heap)
        if best_g.get(state, 1 << 30) < g:
            continue
        if state == shelters:
            return g
        for d in range(4):
            new = []
            occupied = state
            for r in state:
                t = move[r][d]
                if t >= 0 and t not in state:
                    new.append(t)
                else:
                    new.append(r)
            nxt = frozenset(new)
            if len(nxt) != len(state):
                continue
            ng = g + 1
            if ng < best_g.get(nxt, 1 << 30):
                best_g[nxt] = ng
                counter += 1
                heapq.heappush(heap, (ng + hval(nxt), ng, counter, nxt))
    raise ValueError("no solution")


def solve(text):
    costs = []
    for g in parse_regions(text):
        t = time.time()
        c = broadcast_cost(g)
        costs.append(c)
        print(f"  region cost {c} ({time.time() - t:.2f}s)", flush=True)
    product = 1
    for c in costs:
        product *= c
    return product, costs


def main():
    if "--example" in sys.argv:
        print("example region costs:", solve(EXAMPLE)[1])
        return
    path = Path(__file__).resolve().parents[3] / "inputs" / "day10" / "puzzle_input.txt"
    product, costs = solve(path.read_text())
    print("region costs:", costs)
    print(product)


if __name__ == "__main__":
    main()
