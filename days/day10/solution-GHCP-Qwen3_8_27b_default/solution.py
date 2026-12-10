"""Day 10: Icy Expanse.

For each region, find the fewest total instructions to move every robot onto its
own distinct shelter. Each robot's cost is the shortest-path distance to a shelter,
and the total is the minimum-cost perfect matching between robots and shelters
(computed with a bitmask DP). The final answer is the product over all regions.
"""

from __future__ import annotations

from collections import deque
from pathlib import Path

INF = 10**9


def bfs_distances(grid: list[str], start: tuple[int, int]) -> dict[tuple[int, int], int]:
    """BFS from `start`, returning distance to every reachable non-`#` tile."""
    height = len(grid)
    width = len(grid[0])
    dist: dict[tuple[int, int], int] = {start: 0}
    queue: deque[tuple[int, int]] = deque((start,))
    while queue:
        y, x = queue.popleft()
        for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
            if not (0 <= ny < height and 0 <= nx < width):
                continue
            if grid[ny][nx] == "#":
                continue
            cell = (ny, nx)
            if cell in dist:
                continue
            dist[cell] = dist[(y, x)] + 1
            queue.append(cell)
    return dist


def min_instructions_for_region(grid: list[str]) -> int:
    """Minimum total instructions to place every robot in a distinct shelter."""
    robots: list[tuple[int, int]] = []
    shelters: list[tuple[int, int]] = []
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch == "@":
                robots.append((y, x))
            elif ch == "S":
                shelters.append((y, x))

    # costs[r][s] = shortest distance from robot r to shelter s
    costs: list[list[int]] = []
    for robot in robots:
        dist = bfs_distances(grid, robot)
        costs.append([dist.get(shelter, INF) for shelter in shelters])

    # Bitmask DP: dp[mask] = min cost to assign the first popcount(mask) robots
    # to the shelters selected in mask.
    dp = {0: 0}
    for r in range(len(robots)):
        next_dp: dict[int, int] = {}
        for mask, cost in dp.items():
            for s in range(len(shelters)):
                if mask & (1 << s):
                    continue
                step = costs[r][s]
                if step >= INF:
                    continue
                new_mask = mask | (1 << s)
                new_cost = cost + step
                if new_cost < next_dp.get(new_mask, INF):
                    next_dp[new_mask] = new_cost
        dp = next_dp

    return min(dp.values())


def main() -> None:
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day10" / "puzzle_input.txt"
    text = input_path.read_text()

    regions = []
    for block in text.split("\n\n"):
        lines = block.strip("\n").split("\n")
        if lines and lines[0].strip():
            regions.append(lines)

    total = 1
    for grid in regions:
        total *= min_instructions_for_region(grid)
    print(total)


if __name__ == "__main__":
    main()
