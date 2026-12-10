"""Advent of Code 2026 day 10: Icy Expanse."""

import heapq
import itertools
import math
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
INPUT = ROOT / "inputs" / "day10" / "puzzle_input.txt"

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

DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def parse(text):
    return [block.splitlines() for block in text.strip().split("\n\n")]


def neighbours(cells, pos):
    r, c = pos
    for dr, dc in DIRS:
        n = (r + dr, c + dc)
        if n in cells:
            yield n


def bfs(cells, start):
    dist = {start: 0}
    queue = deque([start])
    while queue:
        cur = queue.popleft()
        for n in neighbours(cells, cur):
            if n not in dist:
                dist[n] = dist[cur] + 1
                queue.append(n)
    return dist


def components(cells):
    seen = set()
    for start in sorted(cells):
        if start not in seen:
            comp = set(bfs(cells, start))
            seen |= comp
            yield comp


def min_assignment(robots, shelters, dists):
    """Cheapest way to give each robot its own shelter, ignoring collisions."""
    best = math.inf
    for chosen in itertools.permutations(shelters, len(robots)):
        cost = 0
        for robot, shelter in zip(robots, chosen):
            cost += dists[shelter].get(robot, math.inf)
            if cost >= best:
                break
        best = min(best, cost)
    return best


def solve_component(cells, robots, shelters):
    if not robots:
        return 0
    if len(robots) > len(shelters):
        raise ValueError("more robots than shelters in a component")
    dists = {s: bfs(cells, s) for s in shelters}
    if len(robots) == 1:
        return min(dists[s][robots[0]] for s in shelters)

    # Several robots share a component: A* over joint positions, one robot
    # moving per instruction, with the collision-free assignment as heuristic.
    shelter_set = set(shelters)
    start = tuple(sorted(robots))
    best = {start: 0}
    heap = [(min_assignment(start, shelters, dists), 0, start)]
    while heap:
        _, g, state = heapq.heappop(heap)
        if g > best[state]:
            continue
        if all(p in shelter_set for p in state):
            return g
        occupied = set(state)
        for i, pos in enumerate(state):
            for n in neighbours(cells, pos):
                if n in occupied:
                    continue
                nxt = tuple(sorted(state[:i] + (n,) + state[i + 1 :]))
                if g + 1 < best.get(nxt, math.inf):
                    best[nxt] = g + 1
                    h = min_assignment(nxt, shelters, dists)
                    heapq.heappush(heap, (g + 1 + h, g + 1, nxt))
    raise ValueError("robots cannot all reach shelters")


def region_cost(grid):
    cells = {
        (r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch in ".@S"
    }
    total = 0
    for comp in components(cells):
        robots = sorted(p for p in comp if grid[p[0]][p[1]] == "@")
        shelters = sorted(p for p in comp if grid[p[0]][p[1]] == "S")
        total += solve_component(comp, robots, shelters)
    return total


def part1(text):
    return math.prod(region_cost(grid) for grid in parse(text))


# Part Two: broadcast mode. Every instruction moves every robot that can move.
#
# Each robot lives in its own compartment, so it is a small automaton
# (cell, direction) -> cell. The region needs the shortest instruction word
# that brings every automaton to a shelter at once: a shortest path in the
# product of the automata. A* searches that product, with a pattern database
# heuristic: for every pair of robots, the exact broadcast distance to "both in
# shelters" (backward BFS over the pair's product). Any full solution also
# solves each pair, so the max over pairs is admissible and consistent.


def robot_automata(grid):
    cells = {
        (r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch in ".@S"
    }
    autos = []
    for comp in components(cells):
        robots = [p for p in comp if grid[p[0]][p[1]] == "@"]
        if not robots:
            continue
        if len(robots) > 1:
            raise ValueError("broadcast mode assumes one robot per compartment")
        order = sorted(comp)
        idx = {p: k for k, p in enumerate(order)}
        nxt = tuple(
            tuple(idx.get((r + dr, c + dc), idx[(r, c)]) for r, c in order)
            for dr, dc in DIRS
        )
        goals = frozenset(idx[p] for p in order if grid[p[0]][p[1]] == "S")
        if not goals:
            raise ValueError("robot without a shelter")
        autos.append((len(order), nxt, idx[robots[0]], goals))
    # Robots with an identical compartment and start behave identically.
    return list({(a[1], a[2], a[3]): a for a in autos}.values())


def radix(sizes):
    mult, acc = [], 1
    for n in reversed(sizes):
        mult.append(acc)
        acc *= n
    return mult[::-1], acc


def group_distances(autos):
    """Exact broadcast distance to the goal from every state of a small product."""
    sizes = [a[0] for a in autos]
    mult, total = radix(sizes)
    preds = []
    for n, nxt, _, _ in autos:
        per_dir = []
        for d in range(len(DIRS)):
            p = [[] for _ in range(n)]
            for a in range(n):
                p[nxt[d][a]].append(a)
            per_dir.append(p)
        preds.append(per_dir)

    dist = [-1] * total
    queue = deque()
    for goal in itertools.product(*(a[3] for a in autos)):
        dist[sum(x * m for x, m in zip(goal, mult))] = 0
        queue.append(goal)
    while queue:
        state = queue.popleft()
        nd = dist[sum(x * m for x, m in zip(state, mult))] + 1
        for d in range(len(DIRS)):
            choices = [preds[k][d][x] for k, x in enumerate(state)]
            for prev in itertools.product(*choices):
                e = sum(x * m for x, m in zip(prev, mult))
                if dist[e] < 0:
                    dist[e] = nd
                    queue.append(prev)
    return mult, dist


def broadcast_cost(grid):
    autos = robot_automata(grid)
    n = len(autos)
    if n == 0:
        return 0
    groups = list(itertools.combinations(range(n), min(2, n)))
    tables = []
    for group in groups:
        mult, dist = group_distances([autos[i] for i in group])
        tables.append((group, mult, dist))

    def heuristic(state):
        best = 0
        for group, mult, dist in tables:
            v = dist[sum(state[i] * m for i, m in zip(group, mult))]
            if v < 0:
                return math.inf
            best = max(best, v)
        return best

    nxts = [a[1] for a in autos]
    goals = [a[3] for a in autos]
    start = tuple(a[2] for a in autos)
    best = {start: 0}
    heap = [(heuristic(start), 0, start)]
    while heap:
        _, g, state = heapq.heappop(heap)
        if g > best[state]:
            continue
        if all(x in goal for x, goal in zip(state, goals)):
            return g
        for d in range(len(DIRS)):
            nxt = tuple(nxts[i][d][x] for i, x in enumerate(state))
            if g + 1 < best.get(nxt, math.inf):
                h = heuristic(nxt)
                if h == math.inf:
                    continue
                best[nxt] = g + 1
                heapq.heappush(heap, (g + 1 + h, g + 1, nxt))
    raise ValueError("robots cannot all reach shelters together")


def part2(text):
    return math.prod(broadcast_cost(grid) for grid in parse(text))


def main():
    costs = [region_cost(grid) for grid in parse(EXAMPLE)]
    assert costs == [28, 36, 48], costs
    assert part1(EXAMPLE) == 48384
    costs = [broadcast_cost(grid) for grid in parse(EXAMPLE)]
    assert costs == [21, 16, 34], costs

    path = Path(sys.argv[1]) if len(sys.argv) > 1 else INPUT
    text = path.read_text()
    print("Region costs:", [region_cost(grid) for grid in parse(text)])
    print("Part 1:", part1(text))
    print("Broadcast costs:", [broadcast_cost(grid) for grid in parse(text)])
    print("Part 2:", part2(text))


if __name__ == "__main__":
    main()
