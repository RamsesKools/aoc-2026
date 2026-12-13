"""Advent of Code 2026, Day 10: Icy Expanse (Part One).

For each region, find the fewest instructions needed to move every robot onto
a shelter of its own, then multiply the per-region minimums together.

Each robot moves over path ('.') and shelter ('S') tiles only, and no two
robots may share a tile, so the cheapest plan is a minimum-cost assignment of
robots to distinct shelters, using BFS shortest-path lengths as the costs.
"""

from __future__ import annotations

import itertools
from collections import deque
from math import prod
from pathlib import Path

INPUT = Path(__file__).resolve().parents[3] / "inputs" / "day10" / "puzzle_input.txt"

# Cost used when a robot cannot reach a shelter at all.
UNREACHABLE = 10 ** 9


def parse_regions(text: str):
    """Split the input into regions of (grid, robots, shelters)."""
    regions = []
    for chunk in text.strip().split("\n\n"):
        grid = chunk.split("\n")
        robots, shelters = [], []
        for y, row in enumerate(grid):
            for x, char in enumerate(row):
                if char == "@":
                    robots.append((x, y))
                elif char == "S":
                    shelters.append((x, y))
        regions.append((grid, robots, shelters))
    return regions


def bfs_distances(grid, source):
    """Distance from source to every reachable path or shelter tile."""
    height, width = len(grid), len(grid[0])
    start = (source[1], source[0])
    dist = {start: 0}
    queue = deque([start])
    while queue:
        y, x = queue.popleft()
        step = dist[(y, x)] + 1
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < height and 0 <= nx < width:
                if grid[ny][nx] in ".S" and (ny, nx) not in dist:
                    dist[(ny, nx)] = step
                    queue.append((ny, nx))
    return dist


def hungarian(cost, n):
    """Minimum-cost assignment of an n x n cost matrix (Jonker-Volgenant)."""
    u = [0] * (n + 1)
    v = [0] * (n + 1)
    p = [0] * (n + 1)
    way = [0] * (n + 1)
    for i in range(1, n + 1):
        p[0] = i
        j0 = 0
        minv = [UNREACHABLE * 2] * (n + 1)
        used = [False] * (n + 1)
        while True:
            used[j0] = True
            i0, delta = p[j0], UNREACHABLE * 2
            j1 = -1
            for j in range(1, n + 1):
                if not used[j]:
                    cur = cost[i0 - 1][j - 1] - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j], way[j] = cur, j0
                    if minv[j] < delta:
                        delta, j1 = minv[j], j
            for j in range(n + 1):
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
    total = sum(cost[p[j] - 1][j - 1] for j in range(1, n + 1))
    return total


def brute_force(distances, n):
    """Minimum over all permutations, for cross-checking small regions."""
    best = UNREACHABLE * 2
    for perm in itertools.permutations(range(n)):
        total = sum(distances[i][j] for i, j in enumerate(perm))
        best = min(best, total)
    return best


def region_cost(grid, robots, shelters):
    """Fewest instructions that put every robot on its own shelter."""
    n = len(robots)
    if n != len(shelters):
        raise ValueError(f"region has {n} robots but {len(shelters)} shelters")
    cost = []
    for robot in robots:
        dist = bfs_distances(grid, robot)
        row = []
        for sx, sy in shelters:
            row.append(dist.get((sy, sx), UNREACHABLE))
        cost.append(row)
    total = hungarian(cost, n)
    if total >= UNREACHABLE:
        raise ValueError("no assignment reaches every shelter")
    if n <= 8:
        check = brute_force(cost, n)
        if check != total:
            raise AssertionError(f"assignment {total} disagrees with brute force {check}")
    return total


def main():
    regions = parse_regions(INPUT.read_text())
    print(f"{len(regions)} regions")
    costs = []
    for index, (grid, robots, shelters) in enumerate(regions, start=1):
        cost = region_cost(grid, robots, shelters)
        costs.append(cost)
        print(f"region {index}: {len(robots)} robots -> {cost} instructions")
    print(f"product of minimums: {prod(costs)}")

    # Check against the example from the puzzle text.
    example = """###################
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
#########################"""
    example_costs = [region_cost(*region) for region in parse_regions(example)]
    print(f"example minimums: {example_costs}, product {prod(example_costs)}")
    if example_costs != [28, 36, 48] or prod(example_costs) != 48384:
        raise AssertionError(f"example check failed: {example_costs}")


if __name__ == "__main__":
    main()
