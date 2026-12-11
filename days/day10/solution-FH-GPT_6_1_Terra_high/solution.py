"""Day 10: Icy Expanse."""

from collections import deque
from math import inf, prod
from pathlib import Path


INPUT = Path(__file__).resolve().parents[3] / "inputs/day10/puzzle_input.txt"


def minimum_instructions(region: str) -> int:
    rows = region.splitlines()
    walkable = {
        (x, y)
        for y, row in enumerate(rows)
        for x, tile in enumerate(row)
        if tile in ".@S"
    }
    robots = [(x, y) for y, row in enumerate(rows) for x, tile in enumerate(row) if tile == "@"]
    shelters = [(x, y) for y, row in enumerate(rows) for x, tile in enumerate(row) if tile == "S"]
    if len(robots) != len(shelters):
        raise ValueError("Expected the same number of robots and shelters")

    distances = []
    for start in robots:
        distance = {start: 0}
        queue = deque([start])
        while queue:
            x, y = queue.popleft()
            for neighbor in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if neighbor in walkable and neighbor not in distance:
                    distance[neighbor] = distance[x, y] + 1
                    queue.append(neighbor)
        distances.append([distance.get(shelter, inf) for shelter in shelters])

    # The assignment distance is a lower bound. It is also attainable: combine
    # the chosen paths into a flow and cancel cycles. In the remaining acyclic
    # flow, if a move is blocked, follow outgoing flow from the blocking robot;
    # this eventually reaches an empty tile. Move that chain backwards. Repeat.
    n = len(robots)
    best = [inf] * (1 << n)
    best[0] = 0
    for mask in range(1 << n):
        robot = mask.bit_count()
        if robot == n or best[mask] == inf:
            continue
        for shelter in range(n):
            if not mask & (1 << shelter):
                new_mask = mask | (1 << shelter)
                best[new_mask] = min(best[new_mask], best[mask] + distances[robot][shelter])
    if best[-1] == inf:
        raise ValueError("Not all robots can reach a shelter")
    return int(best[-1])


def solve(text: str) -> int:
    return prod(minimum_instructions(region) for region in text.strip().split("\n\n"))


def isolated_mazes(region: str):
    """Return per-robot transition tables, starts, and goals in isolated mazes."""
    rows = region.splitlines()
    tiles = {(x, y): tile for y, row in enumerate(rows)
             for x, tile in enumerate(row) if tile in '.@S'}
    remaining = set(tiles)
    mazes = []
    while remaining:
        start = next(iter(remaining))
        component = {start}
        remaining.remove(start)
        q = [start]
        for x, y in q:
            for p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if p in remaining:
                    remaining.remove(p)
                    component.add(p)
                    q.append(p)
        starts = [p for p in component if tiles[p] == '@']
        goals = [p for p in component if tiles[p] == 'S']
        if not starts and not goals:
            continue
        if len(starts) != 1 or len(goals) != 1:
            raise ValueError('Broadcast solver requires one robot and one shelter per component')
        positions = sorted(component)
        index = {p: i for i, p in enumerate(positions)}
        steps = [[index.get((x + dx, y + dy), i)
                  for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))]
                 for i, (x, y) in enumerate(positions)]
        mazes.append((steps, index[starts[0]], index[goals[0]]))
    return mazes


def pair_distances(steps_a, steps_b, goal_a, goal_b):
    """Exact distances to the joint goal, ignoring all other robots."""
    n, m = len(steps_a), len(steps_b)
    reverse_a = [[[] for _ in range(n)] for _ in range(4)]
    reverse_b = [[[] for _ in range(m)] for _ in range(4)]
    for i, moves in enumerate(steps_a):
        for d, j in enumerate(moves):
            reverse_a[d][j].append(i)
    for i, moves in enumerate(steps_b):
        for d, j in enumerate(moves):
            reverse_b[d][j].append(i)
    distances = [-1] * (n * m)
    goal = goal_a * m + goal_b
    distances[goal] = 0
    queue = deque([goal])
    while queue:
        state = queue.popleft()
        a, b = divmod(state, m)
        dist = distances[state] + 1
        for d in range(4):
            for previous_a in reverse_a[d][a]:
                for previous_b in reverse_b[d][b]:
                    previous = previous_a * m + previous_b
                    if distances[previous] == -1:
                        distances[previous] = dist
                        queue.append(previous)
    return distances


def minimum_broadcast(region: str) -> int:
    from heapq import heappop, heappush

    mazes = isolated_mazes(region)
    if len(mazes) == 1:
        # Duplicate the only robot to reuse the pair-distance implementation.
        mazes = mazes * 2
    steps = [maze[0] for maze in mazes]
    start = tuple(maze[1] for maze in mazes)
    goal = tuple(maze[2] for maze in mazes)
    pairs = [(i, j, len(steps[j]), pair_distances(steps[i], steps[j], goal[i], goal[j]))
             for i in range(len(mazes)) for j in range(i + 1, len(mazes))]

    def heuristic(state):
        h = 0
        for i, j, size, distances in pairs:
            distance = distances[state[i] * size + state[j]]
            if distance < 0:
                return -1
            h = max(h, distance)
        return h

    h = heuristic(start)
    if h < 0:
        raise ValueError('No broadcast sequence reaches the shelters')
    queue = [(h, 0, start)]
    best = {start: 0}
    while queue:
        _, cost, state = heappop(queue)
        if cost != best[state]:
            continue
        if state == goal:
            return cost
        for d in range(4):
            new = tuple(steps[i][p][d] for i, p in enumerate(state))
            if best.get(new, inf) <= cost + 1:
                continue
            h = heuristic(new)
            if h < 0:
                continue
            best[new] = cost + 1
            heappush(queue, (cost + 1 + h, cost + 1, new))
    raise ValueError('No broadcast sequence reaches the shelters')


def solve_broadcast(text: str) -> int:
    return prod(minimum_broadcast(region) for region in text.strip().split('\n\n'))


if __name__ == "__main__":
    text = INPUT.read_text()
    print(f"Part 1: {solve(text)}")
    print(f"Part 2: {solve_broadcast(text)}")
