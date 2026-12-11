from collections import deque
from heapq import heappop, heappush
from math import prod
from pathlib import Path


def minimum_moves(region):
    rows = region.splitlines()
    cells = {(x, y): len_id for len_id, (x, y) in enumerate(
        ( (x, y) for y, row in enumerate(rows) for x, c in enumerate(row) if c != '#')
    )}
    source, sink = len(cells), len(cells) + 1
    graph = [[] for _ in range(len(cells) + 2)]

    def edge(a, b, capacity, cost):
        graph[a].append([b, len(graph[b]), capacity, cost])
        graph[b].append([a, len(graph[a]) - 1, 0, -cost])

    robots = 0
    for (x, y), a in cells.items():
        if rows[y][x] == '@':
            edge(source, a, 1, 0)
            robots += 1
        if rows[y][x] == 'S':
            edge(a, sink, 1, 0)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + dx, y + dy) in cells:
                edge(a, cells[x + dx, y + dy], robots_capacity, 1)

    potential = [0] * len(graph)
    total = 0
    for _ in range(robots):
        dist = [float('inf')] * len(graph)
        dist[source] = 0
        previous = [None] * len(graph)
        queue = [(0, source)]
        while queue:
            d, u = heappop(queue)
            if d != dist[u]:
                continue
            for i, (v, _, cap, cost) in enumerate(graph[u]):
                nd = d + cost + potential[u] - potential[v]
                if cap and nd < dist[v]:
                    dist[v] = nd
                    previous[v] = (u, i)
                    heappush(queue, (nd, v))
        if previous[sink] is None:
            raise ValueError('Not all robots can reach a shelter')
        for v, d in enumerate(dist):
            if d != float('inf'):
                potential[v] += d
        v = sink
        while v != source:
            u, i = previous[v]
            e = graph[u][i]
            total += e[3]
            e[2] -= 1
            graph[v][e[1]][2] += 1
            v = u
    return total


# A movement edge can carry every robot at different times.
robots_capacity = 10**9


def solve(text):
    return prod(minimum_moves(region) for region in text.strip().split('\n\n'))


if __name__ == '__main__':
    print(solve(Path('inputs/day10/puzzle_input.txt').read_text()))
