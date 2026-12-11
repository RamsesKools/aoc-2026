"""Shortest broadcast sequence for regions with isolated robots."""

from collections import deque
from heapq import heappop, heappush
from itertools import combinations, count
from math import prod


DIRECTIONS = ((0, -1), (0, 1), (-1, 0), (1, 0))


def components(region):
    rows = region.splitlines()
    cells = {
        (x, y): char
        for y, row in enumerate(rows)
        for x, char in enumerate(row)
        if char in ".@S"
    }
    remaining = set(cells)
    result = []
    while remaining:
        start = remaining.pop()
        queue = deque([start])
        positions = [start]
        while queue:
            x, y = queue.popleft()
            for dx, dy in DIRECTIONS:
                neighbor = x + dx, y + dy
                if neighbor in remaining:
                    remaining.remove(neighbor)
                    queue.append(neighbor)
                    positions.append(neighbor)
        robots = [p for p in positions if cells[p] == "@"]
        shelters = [p for p in positions if cells[p] == "S"]
        if not robots and not shelters:
            continue
        if len(robots) != 1 or len(shelters) != 1:
            raise ValueError("broadcast solver requires one robot and shelter per component")
        indices = {p: i for i, p in enumerate(positions)}
        moves = [
            tuple(indices.get((x + dx, y + dy), i) for dx, dy in DIRECTIONS)
            for i, (x, y) in enumerate(positions)
        ]
        predecessors = [[[] for _ in DIRECTIONS] for _ in positions]
        for i, choices in enumerate(moves):
            for direction, destination in enumerate(choices):
                predecessors[destination][direction].append(i)
        result.append((indices[robots[0]], indices[shelters[0]], moves, predecessors))
    return result


def single_distances(component):
    _, goal, moves, _ = component
    distances = [-1] * len(moves)
    distances[goal] = 0
    queue = deque([goal])
    while queue:
        position = queue.popleft()
        for neighbor in moves[position]:
            if distances[neighbor] < 0:
                distances[neighbor] = distances[position] + 1
                queue.append(neighbor)
    return distances


def pair_distances(first, second):
    """Exact remaining broadcast distances for a pair of isolated robots."""
    _, goal_a, moves_a, predecessors_a = first
    _, goal_b, moves_b, predecessors_b = second
    width = len(moves_b)
    distances = [-1] * (len(moves_a) * width)
    goal = goal_a * width + goal_b
    distances[goal] = 0
    queue = deque([goal])
    while queue:
        state = queue.popleft()
        a, b = divmod(state, width)
        next_distance = distances[state] + 1
        for direction in range(4):
            for prev_a in predecessors_a[a][direction]:
                for prev_b in predecessors_b[b][direction]:
                    previous = prev_a * width + prev_b
                    if distances[previous] < 0:
                        distances[previous] = next_distance
                        queue.append(previous)
    return distances


def minimum_broadcasts(region):
    parts = components(region)
    if not parts:
        return 0
    start = tuple(part[0] for part in parts)
    goal = tuple(part[1] for part in parts)
    singles = [single_distances(part) for part in parts]

    # The exact answer for any subset of robots is a lower bound on the
    # answer for all of them. Pair tables are small for the multi-robot
    # regions; for the large two-robot maze, ordinary distances are cheaper.
    pairs = []
    for a, b in combinations(range(len(parts)), 2):
        size = len(parts[a][2]) * len(parts[b][2])
        if size <= 100_000:
            pairs.append((a, b, len(parts[b][2]), pair_distances(parts[a], parts[b])))

    def heuristic(state):
        estimate = 0
        for i, distances in enumerate(singles):
            distance = distances[state[i]]
            if distance < 0:
                return None
            estimate = max(estimate, distance)
        for a, b, width, distances in pairs:
            distance = distances[state[a] * width + state[b]]
            if distance < 0:
                return None
            estimate = max(estimate, distance)
        return estimate

    initial_h = heuristic(start)
    if initial_h is None:
        raise ValueError("no broadcast sequence reaches all shelters")
    serial = count()
    heap = [(initial_h, 0, next(serial), start)]
    best = {start: 0}
    while heap:
        _, cost, _, state = heappop(heap)
        if cost != best[state]:
            continue
        if state == goal:
            return cost
        for direction in range(4):
            next_state = tuple(part[2][position][direction] for part, position in zip(parts, state))
            next_cost = cost + 1
            if next_cost >= best.get(next_state, float("inf")):
                continue
            estimate = heuristic(next_state)
            if estimate is not None:
                best[next_state] = next_cost
                heappush(heap, (next_cost + estimate, next_cost, next(serial), next_state))
    raise ValueError("no broadcast sequence reaches all shelters")


def solve_broadcast(text):
    return prod(minimum_broadcasts(region) for region in text.strip().split("\n\n"))
