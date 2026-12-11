import sys
from collections import deque
from pathlib import Path


def bfs(grid, start):
    dist = {start: 0}
    q = deque([start])
    while q:
        r, c = q.popleft()
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (r + dr, c + dc)
            if n not in dist and 0 <= n[0] < len(grid) and 0 <= n[1] < len(grid[n[0]]) and grid[n[0]][n[1]] != '#':
                dist[n] = dist[(r, c)] + 1
                q.append(n)
    return dist


def assign(cost):
    # Hungarian algorithm, n robots <= m shelters
    INF = float('inf')
    n, m = len(cost), len(cost[0])
    u = [0] * (n + 1); v = [0] * (m + 1); p = [0] * (m + 1); way = [0] * (m + 1)
    for i in range(1, n + 1):
        p[0] = i; j0 = 0
        minv = [INF] * (m + 1); used = [False] * (m + 1)
        while True:
            used[j0] = True
            i0 = p[j0]; delta = INF; j1 = 0
            for j in range(1, m + 1):
                if not used[j]:
                    cur = cost[i0 - 1][j - 1] - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j] = cur; way[j] = j0
                    if minv[j] < delta:
                        delta = minv[j]; j1 = j
            for j in range(m + 1):
                if used[j]:
                    u[p[j]] += delta; v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while j0:
            j1 = way[j0]; p[j0] = p[j1]; j0 = j1
    return sum(cost[p[j] - 1][j - 1] for j in range(1, m + 1) if p[j])


def region_cost(grid):
    robots = [(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == '@']
    shelters = [(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == 'S']
    BIG = 10**6
    cost = []
    for rb in robots:
        d = bfs(grid, rb)
        cost.append([d.get(s, BIG) for s in shelters])
    total = assign(cost)
    assert total < BIG, "unreachable"
    return total


def solve(text):
    prod = 1
    costs = []
    for block in text.strip().split("\n\n"):
        grid = block.splitlines()
        c = region_cost(grid)
        costs.append(c)
        prod *= c
    return prod, costs


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        ex = Path(__file__).with_name("example.txt").read_text()
        print(solve(ex))
    else:
        root = Path(__file__).resolve().parents[3]
        print(solve((root / "inputs/day10/puzzle_input.txt").read_text())[0])
