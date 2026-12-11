import re
from collections import deque
from functools import cache
from heapq import heappop, heappush
from itertools import product
from math import inf, prod
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]


def parse(text):
    for block in re.split(r'\n\s*\n', text.strip()):
        tiles = {(r, c): cell for r, line in enumerate(block.splitlines())
                 for c, cell in enumerate(line) if cell != '#'}
        yield tiles, [p for p in tiles if tiles[p] == '@'], [p for p in tiles if tiles[p] == 'S']


def neighbors(p):
    r, c = p
    return ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1))


def distances(tiles, start):
    dist = {start: 0}
    queue = deque([start])
    while queue:
        p = queue.popleft()
        for q in neighbors(p):
            if q in tiles and q not in dist:
                dist[q] = dist[p] + 1
                queue.append(q)
    return dist


def minimum_steps(tiles, robots, shelters):
    # Any solution induces an assignment, so the cheapest assignment is a lower bound.
    # Its shortest paths form an integer flow with divergence equal to current
    # occupancy minus goal occupancy. While occupancy differs from the goal,
    # the remaining flow has a path from a surplus robot to an empty shelter.
    # That path has an occupied-to-empty edge: execute it and consume one flow
    # unit. This preserves the divergence invariant, with no collision.
    costs = [[dist.get(s, inf) for s in shelters]
             for dist in (distances(tiles, p) for p in robots)]

    @cache
    def assign(mask):
        i = mask.bit_count()
        if i == len(robots):
            return 0
        return min((cost + assign(mask | (1 << j))
                    for j, cost in enumerate(costs[i])
                    if not mask & (1 << j) and cost != inf), default=inf)

    return assign(0)


def broadcast_steps(tiles, robots, shelters):
    start = tuple(robots)
    goal = []
    moves = {}
    reverse = {}
    for robot in robots:
        area = distances(tiles, robot)
        targets = set(area).intersection(shelters)
        assert len(targets) == 1 and set(area).intersection(robots) == {robot}
        goal.append(targets.pop())
        for p in area:
            moves[p] = tuple(q if q in area else p for q in neighbors(p))
            reverse[p] = [[], [], [], []]
        for p in area:
            for d, q in enumerate(moves[p]):
                reverse[q][d].append(p)
    goal = tuple(goal)
    if start == goal:
        return 0

    if len(start) > 5:
        return guided_search(start, goal, moves, reverse)

    # Reverse a broadcast by taking all combinations of individual predecessors
    # for the same direction. Expand a whole layer on the smaller frontier.
    front, back = {start}, {goal}
    seen_front, seen_back = front.copy(), back.copy()
    depth = 0
    while front and back:
        depth += 1
        following = set()
        if len(front) <= len(back):
            for state in front:
                for state2 in zip(*(moves[p] for p in state)):
                    if state2 in seen_back:
                        return depth
                    if state2 not in seen_front:
                        following.add(state2)
            seen_front.update(following)
            front = following
        else:
            for state in back:
                for d in range(4):
                    for state2 in product(*(reverse[p][d] for p in state)):
                        if state2 in seen_front:
                            return depth
                        if state2 not in seen_back:
                            following.add(state2)
            seen_back.update(following)
            back = following
    raise ValueError('No broadcast sequence reaches all shelters')


def guided_search(start, goal, moves, reverse):
    # Any full solution must also solve each projection of the state.
    # Reverse BFS gives the exact remaining distance in each projection.
    patterns = []
    for stride in (1, 3):
        order = sorted(range(len(start)), key=lambda i: (i % stride, i))
        for offset in range(0, len(order), 4):
            indices = tuple(order[offset:offset + 4])
            target = tuple(goal[i] for i in indices)
            dist = {target: 0}
            queue = deque([target])
            while queue:
                state = queue.popleft()
                cost = dist[state] + 1
                for d in range(4):
                    for prev in product(*(reverse[p][d] for p in state)):
                        if prev not in dist:
                            dist[prev] = cost
                            queue.append(prev)
            patterns.append((indices, dist))

    def estimate(state):
        return max(dist.get(tuple(state[i] for i in indices), inf)
                   for indices, dist in patterns)

    queue = [(estimate(start), 0, start)]
    best = {start: 0}
    while queue:
        _, negative_cost, state = heappop(queue)
        cost = -negative_cost
        if cost != best[state]:
            continue
        if state == goal:
            return cost
        for nxt in zip(*(moves[p] for p in state)):
            if cost + 1 < best.get(nxt, inf):
                remaining = estimate(nxt)
                if remaining != inf:
                    best[nxt] = cost + 1
                    heappush(queue, (cost + 1 + remaining, -cost - 1, nxt))
    raise ValueError('No broadcast sequence reaches all shelters')


def main():
    example = (ROOT / 'days/day10/part1.md').read_text().split('```text\n')[1].split('```')[0]
    sample = [minimum_steps(*region) for region in parse(example)]
    assert sample == [28, 36, 48] and prod(sample) == 48384
    text = (ROOT / 'inputs/day10/puzzle_input.txt').read_text()
    steps = [minimum_steps(*region) for region in parse(text)]
    print('Region minima:', steps)
    print('Part One:', prod(steps))
    if (ROOT / 'days/day10/part2.md').exists():
        assert [broadcast_steps(*region) for region in parse(example)] == [21, 16, 34]
        steps = [broadcast_steps(*region) for region in parse(text)]
        print('Broadcast minima:', steps)
        print('Part Two:', prod(steps))


if __name__ == '__main__':
    main()
