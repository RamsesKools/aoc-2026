"""Find the shortest path using matching hierarchical lower and upper bounds."""
from collections import deque
from heapq import heappop, heappush
from pathlib import Path
import re


def parse(text):
    pattern = r'Room "(.)":\s*\n\s*([^\n]+(?:\n[^\n]+)*)\n\s*\n([^\n]+(?:\n[^\n]+)*)'
    return {
        name: (recursive.splitlines(), mundane.splitlines())
        for name, recursive, mundane in re.findall(pattern, text)
    }


def boundary(r, c, side, n):
    return (r == 0, c == n - 1, r == n - 1, c == 0)[side]


def base_costs(grid):
    n = len(grid)
    result = []
    for side in range(4):
        queue = deque((r, c) for r in range(n) for c in range(n)
                      if boundary(r, c, side, n) and grid[r][c] == '.')
        distances = {p: 0 for p in queue}
        while queue:
            r, c = queue.popleft()
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                p = r + dr, c + dc
                if (0 <= p[0] < n and 0 <= p[1] < n
                        and grid[p[0]][p[1]] == '.' and p not in distances):
                    distances[p] = distances[(r, c)] + 1
                    queue.append(p)
        result.append([min((d for (r, c), d in distances.items()
                            if boundary(r, c, target, n)), default=10**100)
                       for target in range(4)])
    return result


def expand(grid, costs, canonical=False):
    n = len(grid)
    directions = [(-1, 0), (0, 1), (1, 0), (0, -1)]
    result = []
    for side in range(4):
        distances = {(r, c, side): 0 for r in range(n) for c in range(n)
                     if boundary(r, c, side, n)
                     and (not canonical or (c if side in (0, 2) else r) == n // 2)}
        heap = [(0, node) for node in distances]
        while heap:
            distance, (r, c, port) = heappop(heap)
            if distance != distances[(r, c, port)]:
                continue
            edges = [((r, c, dest), costs[grid[r][c]][port][dest])
                     for dest in range(4)]
            dr, dc = directions[port]
            if 0 <= r + dr < n and 0 <= c + dc < n:
                edges.append(((r + dr, c + dc, (port + 2) % 4), 1))
            for node, weight in edges:
                new = distance + weight
                if new < distances.get(node, 10**100):
                    distances[node] = new
                    heappush(heap, (new, node))
        result.append([min(distances.get((r, c, target), 10**100) for r in range(n)
                           for c in range(n) if boundary(r, c, target, n)
                           and (not canonical or (c if target in (0, 2) else r) == n // 2))
                       for target in range(4)])
    return result


def lower_bound(rooms, expansions):
    costs = {name: base_costs(mundane)
             for name, (_, mundane) in rooms.items()}
    for _ in range(expansions + 1):
        costs = {name: expand(recursive, costs)
                 for name, (recursive, _) in rooms.items()}
    return costs['T'][3][1]


def upper_bound(rooms, expansions):
    # Restrict crossings of each recursive room to the center of its side.
    # These centers line up between neighboring rooms at every depth, so the
    # resulting path can actually be traversed.
    for _, mundane in rooms.values():
        n = len(mundane)
        for side in range(4):
            openings = [(r, c) for r in range(n) for c in range(n)
                        if boundary(r, c, side, n) and mundane[r][c] == '.']
            expected = [(0, n // 2), (n // 2, n - 1),
                        (n - 1, n // 2), (n // 2, 0)][side]
            assert openings == [expected]
    costs = {name: base_costs(mundane)
             for name, (_, mundane) in rooms.items()}
    for _ in range(expansions):
        costs = {name: expand(recursive, costs, canonical=True)
                 for name, (recursive, _) in rooms.items()}
    return expand(rooms['T'][0], costs)[3][1]


if __name__ == '__main__':
    rooms = parse(Path('inputs/day12/puzzle_input.txt').read_text())
    lower = lower_bound(rooms, 8)
    upper = upper_bound(rooms, 8)
    if lower != upper:
        raise ValueError(f"Bounds do not match: {lower} <= answer <= {upper}")
    print(lower)
