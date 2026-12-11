import sys
from collections import deque
from pathlib import Path

INF = float("inf")


def parse_regions(text):
    regions, cur = [], []
    for line in text.splitlines():
        if line.strip() == "":
            if cur:
                regions.append(cur)
                cur = []
        else:
            cur.append(line.rstrip())
    if cur:
        regions.append(cur)
    return regions


def bfs(grid, start):
    h, w = len(grid), len(grid[0])
    dist = {start: 0}
    q = deque([start])
    while q:
        r, c = q.popleft()
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < h and 0 <= nc < len(grid[nr]) and (nr, nc) not in dist:
                if grid[nr][nc] in ".@S":
                    dist[(nr, nc)] = dist[(r, c)] + 1
                    q.append((nr, nc))
    return dist


def hungarian(cost):
    # cost: n x m with n <= m, returns min total cost
    n, m = len(cost), len(cost[0])
    u = [0] * (n + 1)
    v = [0] * (m + 1)
    p = [0] * (m + 1)
    way = [0] * (m + 1)
    for i in range(1, n + 1):
        p[0] = i
        j0 = 0
        minv = [INF] * (m + 1)
        used = [False] * (m + 1)
        while True:
            used[j0] = True
            i0 = p[j0]
            delta = INF
            j1 = 0
            for j in range(1, m + 1):
                if not used[j]:
                    cur = cost[i0 - 1][j - 1] - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j] = cur
                        way[j] = j0
                    if minv[j] < delta:
                        delta = minv[j]
                        j1 = j
            for j in range(m + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while True:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
            if j0 == 0:
                break
    return -v[0]


def region_cost(grid):
    robots, shelters = [], []
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch == "@":
                robots.append((r, c))
            elif ch == "S":
                shelters.append((r, c))
    if not robots:
        return 0
    cost = []
    for rb in robots:
        d = bfs(grid, rb)
        row = [d.get(s, INF) for s in shelters]
        cost.append(row)
    if len(robots) > len(shelters):
        raise ValueError("more robots than shelters")
    BIG = 10**9
    cost = [[BIG if x == INF else x for x in row] for row in cost]
    # Hungarian requires n <= m (robots <= shelters)
    return int(hungarian(cost))


def solve(text):
    product = 1
    for grid in parse_regions(text):
        product *= region_cost(grid)
    return product


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[2].parent / "inputs/day10/puzzle_input.txt"
    print(solve(Path(path).read_text()))
