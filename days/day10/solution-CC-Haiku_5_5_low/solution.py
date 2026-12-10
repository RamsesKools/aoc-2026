"""Day 10: Icy Expanse.

For each region, BFS from every robot gives the walking distance to every
shelter (crystals block, other robots are ignored). The minimum total cost of
giving each robot its own shelter is a min-cost assignment, solved with the
Hungarian algorithm. The answer is the product over all regions.
"""

import sys
from collections import deque
from pathlib import Path

INF = float("inf")

EXAMPLE = """\
###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################
"""


def parse_regions(text):
    return [block.split("\n") for block in text.strip().split("\n\n")]


def bfs(grid, start):
    rows, cols = len(grid), len(grid[0])
    dist = {start: 0}
    queue = deque([start])
    while queue:
        r, c = queue.popleft()
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if not (0 <= nr < rows and 0 <= nc < len(grid[nr])):
                continue
            if (nr, nc) in dist or grid[nr][nc] not in ".S@":
                continue
            dist[(nr, nc)] = dist[(r, c)] + 1
            queue.append((nr, nc))
    return dist


def hungarian(cost):
    """Min-cost assignment for a square-or-wide matrix (rows <= cols)."""
    n = len(cost)
    m = len(cost[0]) if n else 0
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
    total = 0
    for j in range(1, m + 1):
        if p[j]:
            total += cost[p[j] - 1][j - 1]
    return total


def region_cost(grid):
    robots, shelters = [], []
    for r, line in enumerate(grid):
        for c, ch in enumerate(line):
            if ch == "@":
                robots.append((r, c))
            elif ch == "S":
                shelters.append((r, c))
    if not robots:
        return 0
    cost = []
    for robot in robots:
        dist = bfs(grid, robot)
        cost.append([dist.get(s, INF) for s in shelters])
    total = hungarian(cost)
    if total == INF:
        raise ValueError("a robot cannot reach any shelter")
    return total


def solve(text):
    product = 1
    costs = []
    for grid in parse_regions(text):
        c = region_cost(grid)
        costs.append(c)
        product *= c
    return product, costs


def main():
    if "--example" in sys.argv:
        _, costs = solve(EXAMPLE)
        print("example region costs:", costs)
        return
    path = Path(__file__).resolve().parents[3] / "inputs" / "day10" / "puzzle_input.txt"
    product, costs = solve(path.read_text())
    print("region costs:", costs)
    print(product)


if __name__ == "__main__":
    main()
