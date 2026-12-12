import re
from collections import defaultdict
from heapq import heappop, heappush
from pathlib import Path


def edge(g, a, b, w):
    g[a].append((b, w))
    g[b].append((a, w))


def compress(g, n, final=False):
    # A singleton boundary port cannot contribute to a through path.
    unseen = set(g)
    result = []
    while unseen:
        group = [unseen.pop()]
        for p in group:
            for q, _ in g[p]:
                if q in unseen:
                    unseen.remove(q)
                    group.append(q)
        if final:
            starts = [p for p in group if p[1] == 0]
            ends = {p for p in group if p[1] == n-1}
            queries = [(starts, ends)] if starts and ends else []
        else:
            ports = [p for p in group if 0 in p or n-1 in p]
            queries = (([p], set(ports[i+1:])) for i,p in enumerate(ports[:-1]))
        for starts, ends in queries:
            dist = dict.fromkeys(starts, 0)
            heap = [(0, p) for p in sorted(starts)]
            while ends:
                d, p = heappop(heap)
                if d != dist[p]:
                    continue
                if p in ends:
                    ends.remove(p)
                    result.append(d if final else (starts[0], p, d))
                    if final:
                        break
                for q, w in g[p]:
                    nd = d + w
                    if q not in dist or nd < dist[q]:
                        dist[q] = nd
                        heappush(heap, (nd, q))
    return min(result, default=None) if final else result


def base(grid):
    g = defaultdict(list)
    for r, row in enumerate(grid):
        for c, cell in enumerate(row):
            if cell == '.':
                if r and grid[r-1][c] == '.':
                    edge(g, (r,c), (r-1,c), 1)
                if c and row[c-1] == '.':
                    edge(g, (r,c), (r,c-1), 1)
    return compress(g, len(grid))


def combine(layout, summaries, width, final=False):
    g = defaultdict(list)
    for i, row in enumerate(layout):
        for j, name in enumerate(row):
            r, c = i*width, j*width
            for (a,b), (x,y), d in summaries[name]:
                edge(g, (r+a,c+b), (r+x,c+y), d)
    for r,c in g:
        if r % width == width-1 and (r+1,c) in g:
            edge(g, (r,c), (r+1,c), 1)
        if c % width == width-1 and (r,c+1) in g:
            edge(g, (r,c), (r,c+1), 1)
    return compress(g, len(layout)*width, final)


def solve(text, expansions=8):
    rooms = {name: [b.splitlines() for b in body.strip().split('\n\n')]
             for name, body in re.findall(r'Room "(.)":\s*(.*?)(?=\nRoom |\Z)', text, re.S)}
    width = len(rooms['T'][1])
    summaries = {name: base(grid) for name, (_, grid) in rooms.items()}
    for _ in range(expansions):
        summaries = {name: combine(layout, summaries, width) for name, (layout, _) in rooms.items()}
        width *= len(rooms['T'][0])
    return combine(rooms['T'][0], summaries, width, final=True)


if __name__ == '__main__':
    day = Path(__file__).resolve().parents[1]
    example = (day / 'part1.md').read_text().split('```text')[1].split('```')[0]
    assert solve(example, 0) == 40
    assert solve(example) == 19472200
    print(solve((day.parents[1] / 'inputs/day12/puzzle_input.txt').read_text()))
