"""Check that each region's answer is achievable one legal instruction at a time.

The matching cost is a lower bound (every robot has to walk to its shelter), so
a legal move sequence of that length proves it is the minimum.
"""

from itertools import permutations
from math import prod

from solution import EXAMPLE, INPUT, distances, find, fewest_instructions, parse


def best_targets(grid, robots, shelters):
    """Optimal assignment by bitmask DP, independent of the Hungarian code."""
    dists = [distances(grid, r) for r in robots]
    best = {0: (0, [])}
    for dist in dists:
        step = {}
        for mask, (total, chosen) in best.items():
            for j, s in enumerate(shelters):
                if mask >> j & 1 or s not in dist:
                    continue
                new = (total + dist[s], chosen + [s])
                key = mask | 1 << j
                if key not in step or new[0] < step[key][0]:
                    step[key] = new
        best = step
    return min(best.values())


def path(grid, start, end):
    dist = distances(grid, end)
    cells = [start]
    while cells[-1] != end:
        r, c = cells[-1]
        cells.append(
            next(
                n
                for n in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1))
                if dist.get(n) == dist[r, c] - 1
            )
        )
    return cells


def simulate(grid):
    robots, shelters = find(grid, "@"), find(grid, "S")
    total, targets = best_targets(grid, robots, shelters)
    goal = dict(zip(robots, targets))  # robot position -> its shelter
    moves = 0

    def move(a, b):
        nonlocal moves
        assert abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1
        assert grid[b[0]][b[1]] != "#" and b not in goal
        goal[b] = goal.pop(a)
        moves += 1

    while unfinished := [p for p, t in goal.items() if p != t]:
        a = unfinished[0]
        t = goal[a]
        if t in goal:
            # Shelter is taken by a robot headed elsewhere: trade destinations.
            goal[a], goal[t] = goal[t], t
            continue
        route = path(grid, a, t)
        blockers = [i for i, p in enumerate(route) if p in goal]
        # Front robot advances to the shelter, each one behind fills the gap.
        end = len(route) - 1
        new_goals = [goal[route[i]] for i in blockers[1:]] + [t]
        for i, new_goal in reversed(list(zip(blockers, new_goals))):
            goal[route[i]] = new_goal
            for k in range(i, end):
                move(route[k], route[k + 1])
            end = i

    assert set(goal) <= set(shelters) and len(goal) == len(robots)
    assert moves == total, (moves, total)
    return moves


for name, text in (("example", EXAMPLE), ("input", INPUT.read_text())):
    results = [simulate(g) for g in parse(text)]
    assert results == [fewest_instructions(g) for g in parse(text)]
    print(name, results, prod(results))
