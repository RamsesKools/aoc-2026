"""Day 10: robots are interchangeable, so the answer per region is a min-cost
matching of robots to shelters by shortest-path distance (a blocked robot can
simply hand its target over to the blocker, so collisions cost nothing extra)."""

from collections import deque
from math import prod
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def distances(grid, start):
    dist = {start: 0}
    queue = deque([start])
    while queue:
        r, c = queue.popleft()
        for n in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            y, x = n
            if (
                0 <= y < len(grid)
                and 0 <= x < len(grid[y])
                and grid[y][x] != "#"
                and n not in dist
            ):
                dist[n] = dist[(r, c)] + 1
                queue.append(n)
    return dist


def hungarian(cost):
    """Minimum cost of assigning every row to a distinct column (rows <= cols)."""
    n, m = len(cost), len(cost[0])
    assert n <= m
    inf = float("inf")
    u, v, match, way = [0] * (n + 1), [0] * (m + 1), [0] * (m + 1), [0] * (m + 1)
    for i in range(1, n + 1):
        match[0] = i
        j0 = 0
        low = [inf] * (m + 1)
        used = [False] * (m + 1)
        while match[j0]:
            used[j0] = True
            i0, delta, j1 = match[j0], inf, None
            for j in range(1, m + 1):
                if not used[j]:
                    cur = cost[i0 - 1][j - 1] - u[i0] - v[j]
                    if cur < low[j]:
                        low[j], way[j] = cur, j0
                    if low[j] < delta:
                        delta, j1 = low[j], j
            for j in range(m + 1):
                if used[j]:
                    u[match[j]] += delta
                    v[j] -= delta
                else:
                    low[j] -= delta
            j0 = j1
        while j0:
            match[j0] = match[way[j0]]
            j0 = way[j0]
    return sum(cost[match[j] - 1][j - 1] for j in range(1, m + 1) if match[j])


def solve_region(region):
    grid = region.splitlines()
    cells = {(r, c): ch for r, row in enumerate(grid) for c, ch in enumerate(row)}
    robots = [p for p, ch in cells.items() if ch == "@"]
    shelters = [p for p, ch in cells.items() if ch == "S"]
    big = 10**9  # unreachable
    cost = []
    for robot in robots:
        d = distances(grid, robot)
        cost.append([d.get(s, big) for s in shelters])
    total = hungarian(cost)
    assert total < big
    return total


def regions(text):
    return [r for r in text.strip().split("\n\n") if r.strip()]


def main():
    example = (ROOT / "days/day10/part1.md").read_text().split("```text\n")[1]
    got = [solve_region(r) for r in regions(example.split("```")[0])]
    assert got == [28, 36, 48], got

    text = (ROOT / "inputs/day10/puzzle_input.txt").read_text()
    results = []
    for region in regions(text):
        results.append(solve_region(region))
        print(
            f"robots={region.count('@')} shelters={region.count('S')} min={results[-1]}"
        )
    print("Part 1:", prod(results))


if __name__ == "__main__":
    main()
