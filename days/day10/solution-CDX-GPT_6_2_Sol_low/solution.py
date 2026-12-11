from collections import deque
from heapq import heappop, heappush
from itertools import combinations
from math import prod
from pathlib import Path


def minimum_moves(region):
    tiles = {(r, c): tile for r, row in enumerate(region.splitlines())
             for c, tile in enumerate(row) if tile != '#'}
    robots = [p for p, tile in tiles.items() if tile == '@']
    shelters = [p for p, tile in tiles.items() if tile == 'S']

    # Matched shortest paths form a flow with balance equal to current
    # occupancy minus desired occupancy. A surplus tile reaches a deficit
    # tile along remaining flow: otherwise its reachable set has positive
    # balance but no outgoing flow. Move across the first occupied-to-empty
    # edge on that path and subtract that unit of flow to preserve balance.
    # Thus collisions never force moves beyond the matching cost.
    costs = {0: 0}
    for start in robots:
        distance = {start: 0}
        queue = deque([start])
        while queue:
            r, c = queue.popleft()
            for point in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                if point in tiles and point not in distance:
                    distance[point] = distance[r, c] + 1
                    queue.append(point)
        next_costs = {}
        for i, shelter in enumerate(shelters):
            if shelter not in distance:
                continue
            bit = 1 << i
            for used, cost in costs.items():
                if not used & bit:
                    mask = used | bit
                    total = cost + distance[shelter]
                    if mask not in next_costs or total < next_costs[mask]:
                        next_costs[mask] = total
        costs = next_costs
    return min(costs.values())


def part1(text):
    return prod(minimum_moves(region) for region in text.strip().split('\n\n'))


def reverse_distances(left, right):
    """Exact broadcast distance to the two shelters, indexed by tile pair."""
    width = len(right[0])
    distances = [-1] * (len(left[0]) * width)
    distances[0] = 0
    queue = deque([0])
    while queue:
        pair = queue.popleft()
        a, b = divmod(pair, width)
        step = distances[pair] + 1
        for d in range(4):
            for p in left[d][a]:
                for q in right[d][b]:
                    previous = p * width + q
                    if distances[previous] == -1:
                        distances[previous] = step
                        queue.append(previous)
    return distances


def minimum_broadcast(region):
    tiles = {(r, c): tile for r, line in enumerate(region.splitlines())
             for c, tile in enumerate(line) if tile != '#'}
    deltas = ((-1, 0), (1, 0), (0, -1), (0, 1))
    starts, moves, reverse = [], [], []
    unseen = set(tiles)
    for goal in (p for p in tiles if tiles[p] == 'S'):
        if goal not in unseen:
            continue
        positions = [goal]
        indices = {goal: 0}
        unseen.remove(goal)
        for r, c in positions:
            for dr, dc in deltas:
                p = r + dr, c + dc
                if p in unseen:
                    unseen.remove(p)
                    indices[p] = len(positions)
                    positions.append(p)
        robots = [i for i, p in enumerate(positions) if tiles[p] == '@']
        if not robots:
            continue
        if len(robots) != 1 or sum(tiles[p] == 'S' for p in positions) != 1:
            raise ValueError('Expected one robot and one shelter per occupied component')
        starts.append(robots[0])
        transitions = []
        predecessors = []
        for dr, dc in deltas:
            forward = [indices.get((r + dr, c + dc), i)
                       for i, (r, c) in enumerate(positions)]
            backward = [[] for _ in positions]
            for i, target in enumerate(forward):
                backward[target].append(i)
            transitions.append(forward)
            predecessors.append(backward)
        moves.append(transitions)
        reverse.append(predecessors)

    if sum(tile == '@' for tile in tiles.values()) != len(starts):
        raise ValueError('Some robots have no reachable shelter')
    start = tuple(starts)
    if len(start) < 2:
        return minimum_moves(region)
    if len(start) == 2:
        return reverse_distances(*reverse)[start[0] * len(moves[1][0]) + start[1]]

    # Solving any pair is a relaxation of solving the entire group.
    pairs = [(i, j, len(moves[j][0]), reverse_distances(reverse[i], reverse[j]))
             for i, j in combinations(range(len(start)), 2)]

    def estimate(state):
        bound = 0
        for i, j, width, distances in pairs:
            value = distances[state[i] * width + state[j]]
            if value < 0:
                return None
            bound = max(bound, value)
        return bound

    best = {start: 0}
    queue = [(estimate(start), 0, start)]
    by_direction = list(zip(*moves))
    while queue:
        _, neg_steps, state = heappop(queue)
        steps = -neg_steps
        if best[state] != steps:
            continue
        if not any(state):
            return steps
        steps += 1
        for direction in by_direction:
            target = tuple(move[p] for move, p in zip(direction, state))
            if best.get(target, steps + 1) <= steps:
                continue
            remaining = estimate(target)
            if remaining is not None:
                best[target] = steps
                heappush(queue, (steps + remaining, -steps, target))
    raise ValueError('No broadcast sequence reaches all shelters')


def part2(text):
    return prod(minimum_broadcast(region) for region in text.strip().split('\n\n'))


if __name__ == '__main__':
    path = Path(__file__).resolve().parents[3] / 'inputs/day10/puzzle_input.txt'
    text = path.read_text()
    print(part1(text))
    print(part2(text))
