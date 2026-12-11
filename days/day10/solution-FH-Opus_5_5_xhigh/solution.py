"""Advent of Code 2026 day 10: Icy Expanse."""
import heapq
import sys
from collections import deque
from math import prod
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))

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


def neighbours(grid, p):
    r, c = p
    for dr, dc in DIRS:
        nr, nc = r + dr, c + dc
        if 0 <= nr < len(grid) and 0 <= nc < len(grid[nr]) and grid[nr][nc] != "#":
            yield (nr, nc)


def bfs(grid, start):
    dist = {start: 0}
    q = deque([start])
    while q:
        p = q.popleft()
        for n in neighbours(grid, p):
            if n not in dist:
                dist[n] = dist[p] + 1
                q.append(n)
    return dist


def joint_search(grid, robots, shelters):
    """Exact search over joint robot positions (robots can't share a tile)."""
    goal = frozenset(shelters)
    start = frozenset(robots)
    dist_to = {s: bfs(grid, s) for s in shelters}

    def h(state):
        # admissible: each robot needs at least its distance to the nearest shelter
        return sum(min(dist_to[s].get(p, 10**9) for s in shelters) for p in state)

    best = {start: 0}
    pq = [(h(start), 0, tuple(sorted(start)))]
    while pq:
        f, g, st = heapq.heappop(pq)
        state = frozenset(st)
        if best.get(state, 10**18) < g:
            continue
        if state == goal:
            return g
        for p in state:
            for n in neighbours(grid, p):
                if n in state:
                    continue
                ns = (state - {p}) | {n}
                if g + 1 < best.get(ns, 10**18):
                    best[ns] = g + 1
                    heapq.heappush(pq, (g + 1 + h(ns), g + 1, tuple(sorted(ns))))
    raise ValueError("no solution")


def solve_region(block):
    grid = block.splitlines()
    cells = [(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch != "#"]
    comp = {}
    total = 0
    for cell in cells:
        if cell in comp:
            continue
        reach = bfs(grid, cell)
        for p in reach:
            comp[p] = cell
        robots = [p for p in reach if grid[p[0]][p[1]] == "@"]
        shelters = [p for p in reach if grid[p[0]][p[1]] == "S"]
        if len(robots) != len(shelters):
            if robots:
                raise ValueError(f"{len(robots)} robots but {len(shelters)} shelters in a component")
            continue
        if len(robots) == 1:
            total += reach[shelters[0]] if robots[0] == cell else bfs(grid, robots[0])[shelters[0]]
        elif robots:
            total += joint_search(grid, robots, shelters)
    return total


def part1(text):
    return prod(solve_region(b) for b in text.strip().split("\n\n"))


def main():
    ex = [solve_region(b) for b in EXAMPLE.strip().split("\n\n")]
    print("example regions:", ex, "product:", part1(EXAMPLE))
    assert ex == [28, 36, 48] and part1(EXAMPLE) == 48384
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "inputs/day10/puzzle_input.txt"
    text = path.read_text()
    print("regions:", [solve_region(b) for b in text.strip().split("\n\n")])
    print("Part 1:", part1(text))


if __name__ == "__main__":
    main()
