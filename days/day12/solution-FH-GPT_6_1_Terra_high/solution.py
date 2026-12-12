"""Day 12: exact shortest paths through hierarchically expanded rooms.

Each expanded room may have many boundary openings, but most are dead ends.
For these schematics, every pair of distinct connected boundary openings is
among the four central openings. We verify this invariant for every room type
at every level. Consequently all other openings are irrelevant to paths through
the room: two adjoining noncentral openings only form an isolated pair.
"""

from collections import deque
from heapq import heappop, heappush
from pathlib import Path
import argparse
import re

INF = float("inf")


def parse(text):
    pieces = re.split(r'Room "(.)":\s*\n', text.strip())
    if len(pieces) < 3 or pieces[0].strip():
        raise ValueError("Invalid room schematic")
    rooms = {}
    for i in range(1, len(pieces), 2):
        name, body = pieces[i:i + 2]
        diagrams = body.strip().split("\n\n")
        if len(diagrams) != 2:
            raise ValueError(f"Expected two diagrams for {name}")
        rooms[name] = tuple(d.splitlines() for d in diagrams)
    n = len(next(iter(rooms.values()))[0])
    if n < 3 or n % 2 == 0:
        raise ValueError("Expected an odd room size of at least 3")
    for name, (recursive, mundane) in rooms.items():
        if any(len(grid) != n or any(len(row) != n for row in grid)
               for grid in (recursive, mundane)):
            raise ValueError(f"Invalid dimensions for {name}")
        if any(c not in rooms for row in recursive for c in row):
            raise ValueError(f"Unknown room in {name}")
        if any(c not in '.#' for row in mundane for c in row):
            raise ValueError(f"Invalid maze in {name}")
        mid = n // 2
        for x in range(n):
            for y in range(n):
                if x in (0, n - 1) or y in (0, n - 1):
                    is_door = (x, y) in ((0, mid), (mid, n - 1),
                                         (n - 1, mid), (mid, 0))
                    if (mundane[x][y] == '.') != is_door:
                        raise ValueError(f"Unexpected doorway in {name}")
    return rooms


def mundane_distances(maze):
    n = len(maze)
    mid = n // 2
    doors = [(0, mid), (mid, n - 1), (n - 1, mid), (mid, 0)]
    result = []
    for start in doors:
        distances = {start: 0}
        queue = deque([start])
        while queue:
            x, y = queue.popleft()
            for xx, yy in ((x - 1, y), (x, y + 1), (x + 1, y), (x, y - 1)):
                if (0 <= xx < n and 0 <= yy < n and maze[xx][yy] == '.'
                        and (xx, yy) not in distances):
                    distances[xx, yy] = distances[x, y] + 1
                    queue.append((xx, yy))
        result.append([distances.get(door, INF) for door in doors])
    return result


def expand_distances(pattern, child_distances):
    """Compress one recursive level, checking its boundary invariant."""
    n = len(pattern)
    count = n * n * 4
    graph = [[] for _ in range(count)]
    parents = list(range(count))

    def root(x):
        while x != parents[x]:
            parents[x] = parents[parents[x]]
            x = parents[x]
        return x

    def add(a, b, weight):
        graph[a].append((b, weight))
        graph[b].append((a, weight))
        parents[root(a)] = root(b)

    # For each child, its four nodes stand for N, E, S, W central doors.
    for x, row in enumerate(pattern):
        for y, name in enumerate(row):
            node = (x * n + y) * 4
            costs = child_distances[name]
            for a in range(4):
                for b in range(a + 1, 4):
                    if costs[a][b] != INF:
                        add(node + a, node + b, costs[a][b])
            if x:
                add(node, node - 4 * n + 2, 1)
            if y:
                add(node + 3, node - 4 + 1, 1)

    # The boundary of this n*n arrangement has n central child doors per
    # side. All other openings of a child are isolated by the previous
    # level's invariant, so they cannot join two parent boundary openings.
    boundary = []
    for i in range(n):
        boundary.extend([(i * 4, 0, i),
                         ((i * n + n - 1) * 4 + 1, 1, i),
                         (((n - 1) * n + i) * 4 + 2, 2, i),
                         ((i * n) * 4 + 3, 3, i)])
    components = {}
    for node, side, offset in boundary:
        components.setdefault(root(node), []).append((side, offset))
    for entries in components.values():
        if len(entries) > 1 and any(offset != n // 2 for _, offset in entries):
            raise ValueError("Boundary compression invariant does not hold")

    middle = n // 2
    doors = [middle * 4, (middle * n + n - 1) * 4 + 1,
             ((n - 1) * n + middle) * 4 + 2, middle * n * 4 + 3]
    result = []
    for source in doors:
        distances = [INF] * count
        distances[source] = 0
        heap = [(0, source)]
        while heap:
            distance, node = heappop(heap)
            if distance != distances[node]:
                continue
            for dest, weight in graph[node]:
                candidate = distance + weight
                if candidate < distances[dest]:
                    distances[dest] = candidate
                    heappush(heap, (candidate, dest))
        result.append([distances[door] for door in doors])
    return result


def solve(text, expansions=8):
    rooms = parse(text)
    distances = {name: mundane_distances(maze) for name, (_, maze) in rooms.items()}
    # The original T is already recursive, before the requested expansions.
    for _ in range(expansions + 1):
        distances = {name: expand_distances(pattern, distances)
                     for name, (pattern, _) in rooms.items()}
    answer = distances['T'][3][1]
    if answer == INF:
        raise ValueError("No path from left to right")
    return answer


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('input', nargs='?', type=Path,
                        default=Path(__file__).resolve().parents[3] / 'inputs/day12/puzzle_input.txt')
    parser.add_argument('--expansions', type=int, default=8)
    args = parser.parse_args()
    print(solve(args.input.read_text(), args.expansions))


if __name__ == '__main__':
    main()
