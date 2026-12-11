"""Day 10: Icy Expanse.

For each region, find the minimum total number of moves to place every robot
on its own shelter. Distances are BFS shortest paths over non-crystal tiles;
the cheapest robot-to-shelter assignment is found with bitmask DP.
"""

import sys
from collections import deque
from functools import lru_cache
from pathlib import Path

DEFAULT_INPUT = Path(__file__).resolve().parents[3] / "inputs" / "day10" / "puzzle_input.txt"


def parse_regions(text: str) -> list[list[str]]:
    regions: list[list[str]] = []
    current: list[str] = []
    for line in text.splitlines():
        if line.strip() == "":
            if current:
                regions.append(current)
                current = []
        else:
            current.append(line.rstrip())
    if current:
        regions.append(current)
    return regions


def bfs(grid: list[str], start: tuple[int, int]) -> dict[tuple[int, int], int]:
    dist = {start: 0}
    queue = deque([start])
    while queue:
        r, c = queue.popleft()
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < len(grid) and 0 <= nc < len(grid[nr]):
                if grid[nr][nc] != "#" and (nr, nc) not in dist:
                    dist[(nr, nc)] = dist[(r, c)] + 1
                    queue.append((nr, nc))
    return dist


def min_total(region: list[str]) -> int:
    robots = []
    shelters = []
    for r, row in enumerate(region):
        for c, ch in enumerate(row):
            if ch == "@":
                robots.append((r, c))
            elif ch == "S":
                shelters.append((r, c))
    if len(robots) != len(shelters):
        raise ValueError(f"robots={len(robots)} shelters={len(shelters)}")
    n = len(robots)
    if n == 0:
        return 0

    INF = float("inf")
    cost = [[INF] * n for _ in range(n)]
    for i, start in enumerate(robots):
        dist = bfs(region, start)
        for j, shelter in enumerate(shelters):
            cost[i][j] = dist.get(shelter, INF)

    # dp[mask] = min cost to assign the first popcount(mask) robots to the shelters in mask
    dp = [INF] * (1 << n)
    dp[0] = 0
    for mask in range(1 << n):
        if dp[mask] == INF:
            continue
        robot = bin(mask).count("1")
        if robot >= n:
            continue
        for j in range(n):
            if not mask & (1 << j):
                nm = mask | (1 << j)
                val = dp[mask] + cost[robot][j]
                if val < dp[nm]:
                    dp[nm] = val
    best = dp[(1 << n) - 1]
    if best == INF:
        raise ValueError("no assignment of robots to shelters exists")
    return int(best)


def solve(text: str) -> int:
    product = 1
    for region in parse_regions(text):
        product *= min_total(region)
    return product


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_INPUT
    print(solve(path.read_text()))


if __name__ == "__main__":
    main()
