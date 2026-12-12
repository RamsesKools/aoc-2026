import re
import sys
from collections import defaultdict
from heapq import heappop, heappush
from pathlib import Path

# Sides are north, east, south, west; offsets increase right or down.
DELTAS = [(-1, 0), (0, 1), (1, 0), (0, -1)]


def distances(graph, source):
    best = {source: 0}
    queue = [(0, source)]
    while queue:
        d, u = heappop(queue)
        if d != best[u]:
            continue
        yield u, d
        for v, w in graph[u]:
            nd = d + w
            if v not in best or nd < best[v]:
                best[v] = nd
                heappush(queue, (nd, v))


def summarize(graph, boundary):
    return [(a, b, d) for u, a in boundary.items()
            for v, d in distances(graph, u)
            if v in boundary and a < (b := boundary[v])]


def mundane(grid):
    n = len(grid)
    graph = {(r, c): [] for r in range(n) for c in range(n) if grid[r][c] == '.'}
    for (r, c), edges in graph.items():
        for dr, dc in DELTAS:
            v = (r + dr, c + dc)
            if v in graph:
                edges.append((v, 1))
    boundary = {}
    for i in range(n):
        for side, u in enumerate(((0, i), (i, n-1), (n-1, i), (i, 0))):
            if u in graph:
                boundary[u] = (side, i)
    return summarize(graph, boundary)


def compose(grid, summaries, size, final=False):
    n = len(grid)
    graph = defaultdict(list)
    boundary = {}

    def edge(a, b, w):
        graph[a].append((b, w))
        graph[b].append((a, w))

    for r, row in enumerate(grid):
        for c, k in enumerate(row):
            for (s, i), (t, j), d in summaries[k]:
                edge((r, c, s, i), (r, c, t, j), d)
    for u in list(graph):
        r, c, s, i = u
        dr, dc = DELTAS[s]
        rr, cc = r + dr, c + dc
        if not (0 <= rr < n and 0 <= cc < n):
            boundary[u] = (s, (c if s % 2 == 0 else r) * size + i)
        elif s in (1, 2) and (v := (rr, cc, (s + 2) % 4, i)) in graph:
            edge(u, v, 1)
    if final:
        source = (-1, -1, -1, -1)
        for u, (s, _) in boundary.items():
            if s == 3:
                graph[source].append((u, 0))
        return next((d for u, d in distances(graph, source)
                     if u in boundary and boundary[u][0] == 1), None)
    return summarize(graph, boundary)


def solve(text, expansions=8):
    rooms = re.findall(r'Room "(.)":\s+([\w\n]+?)\n\s+([.#\n]+)', text)
    grids = {k: a.split() for k, a, _ in rooms}
    sizes = {len(b.split()) for _, _, b in rooms}
    size, = sizes
    summaries = {k: mundane(b.split()) for k, _, b in rooms}
    for _ in range(expansions):
        summaries = {k: compose(grid, summaries, size) for k, grid in grids.items()}
        size *= len(grids['T'])
    return compose(grids['T'], summaries, size, final=True)


if __name__ == '__main__':
    if '--test' in sys.argv:
        example = (Path(__file__).resolve().parents[1] / 'part1.md').read_text().split('```text')[1].split('```')[0]
        assert solve(example, 0) == 40
        assert solve(example) == 19472200
        print('Examples passed')
    else:
        print(solve(Path('inputs/day12/puzzle_input.txt').read_text()))
