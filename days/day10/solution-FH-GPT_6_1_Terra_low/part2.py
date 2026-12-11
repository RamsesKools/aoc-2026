from collections import deque
from heapq import heappop, heappush
from itertools import combinations
from math import prod
from pathlib import Path

DIRECTIONS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def minimum_broadcast(region):
    rows = region.splitlines()
    cells = {(x, y) for y, row in enumerate(rows) for x, c in enumerate(row) if c != '#'}
    starts = [(x, y) for y, row in enumerate(rows) for x, c in enumerate(row) if c == '@']
    components = []
    for start in starts:
        component = {start}
        queue = [start]
        for x, y in queue:
            for dx, dy in DIRECTIONS:
                p = (x + dx, y + dy)
                if p in cells and p not in component:
                    component.add(p)
                    queue.append(p)
        if any(start in c for c in components):
            raise ValueError('This solver requires robots in separate components')
        components.append(component)
    moves, reverse, goals, distances = [], [], [], []
    for start, component in zip(starts, components):
        positions = [start] + sorted(component - {start})
        ids = {p: i for i, p in enumerate(positions)}
        shelters = [ids[x, y] for x, y in positions if rows[y][x] == 'S']
        if len(shelters) != 1:
            raise ValueError('Each robot needs one shelter in its component')
        goal = shelters[0]
        goals.append(goal)
        move = [[ids.get((x + dx, y + dy), i) for dx, dy in DIRECTIONS] for i, (x, y) in enumerate(positions)]
        rev = [[[] for _ in DIRECTIONS] for _ in positions]
        for i, options in enumerate(move):
            for d, j in enumerate(options):
                rev[j][d].append(i)
        dist = [-1] * len(positions)
        dist[goal] = 0
        q = deque([goal])
        while q:
            a = q.popleft()
            for b in move[a]:
                if dist[b] < 0:
                    dist[b] = dist[a] + 1
                    q.append(b)
        moves.append(move); reverse.append(rev); distances.append(dist)

    pairs = []
    for i, j in combinations(range(len(starts)), 2):
        n, m = len(moves[i]), len(moves[j])
        # Pair tables make a stronger lower bound for small mazes.
        if n * m > 100000:
            continue
        dist = [-1] * (n * m)
        end = goals[i] * m + goals[j]
        dist[end] = 0
        q = deque([end])
        while q:
            v = q.popleft()
            a, b = divmod(v, m)
            for d in range(4):
                for x in reverse[i][a][d]:
                    for y in reverse[j][b][d]:
                        u = x * m + y
                        if dist[u] < 0:
                            dist[u] = dist[v] + 1
                            q.append(u)
        pairs.append((i, j, m, dist))

    def heuristic(state):
        h = max(distances[i][v] for i, v in enumerate(state))
        for i, j, m, dist in pairs:
            d = dist[state[i] * m + state[j]]
            if d < 0:
                return float('inf')
            h = max(h, d)
        return h

    start = (0,) * len(starts)
    goal = tuple(goals)
    best = {start: 0}
    q = [(heuristic(start), 0, start)]
    while q:
        _, cost, state = heappop(q)
        if cost != best[state]:
            continue
        if state == goal:
            return cost
        for d in range(4):
            new = tuple(moves[i][v][d] for i, v in enumerate(state))
            nc = cost + 1
            if nc < best.get(new, float('inf')):
                h = heuristic(new)
                if h != float('inf'):
                    best[new] = nc
                    heappush(q, (nc + h, nc, new))
    raise ValueError('No broadcast solution')


def solve(text):
    return prod(minimum_broadcast(r) for r in text.strip().split('\n\n'))


if __name__ == '__main__':
    import sys
    regions = Path('inputs/day10/puzzle_input.txt').read_text().strip().split('\n\n')
    values = [minimum_broadcast(regions[int(i)]) for i in sys.argv[1:]] if len(sys.argv) > 1 else [minimum_broadcast(r) for r in regions]
    print(values, prod(values), flush=True)
