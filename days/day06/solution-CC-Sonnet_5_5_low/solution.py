from collections import defaultdict, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]

EXAMPLE = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3"""


def parse(text):
    graph = defaultdict(set)
    for line in text.split():
        a, rest = line.split("-")
        for b in rest.split(","):
            graph[int(a)].add(int(b))
            graph[int(b)].add(int(a))
    return graph


def distances(graph, start):
    dist = {start: 0}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for other in graph[node]:
            if other not in dist:
                dist[other] = dist[node] + 1
                queue.append(other)
    return dist


def layout(graph):
    """Embed the graph as an n x n grid and verify every edge matches."""
    n = round(len(graph) ** 0.5)
    assert n * n == len(graph)
    corners = [v for v in graph if len(graph[v]) == 2]
    assert len(corners) == 4
    a = distances(graph, corners[0])
    # an adjacent corner is n-1 steps away
    other = next(c for c in corners[1:] if a[c] == n - 1)
    b = distances(graph, other)
    pos = {v: ((a[v] + b[v] - (n - 1)) // 2, (a[v] - b[v] + (n - 1)) // 2) for v in graph}
    grid = {p: v for v, p in pos.items()}
    assert set(grid) == {(r, c) for r in range(n) for c in range(n)}
    for (r, c), v in grid.items():
        expected = {grid[q] for q in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)) if q in grid}
        assert graph[v] == expected
    return n, grid


def part1(text):
    n, grid = layout(parse(text))
    assert n % 2 == 1
    return grid[n // 2, n // 2]


def locate(text, anchors, target):
    """Try all rotations/flips; translate so the anchor lights land on their coordinates."""
    _, grid = layout(parse(text))
    pos = {v: p for p, v in grid.items()}
    first = next(iter(anchors))
    found = set()
    for swap in (False, True):
        for sx in (1, -1):
            for sy in (1, -1):

                def turn(v):
                    r, c = pos[v]
                    if swap:
                        r, c = c, r
                    return sx * r, sy * c

                dx = anchors[first][0] - turn(first)[0]
                dy = anchors[first][1] - turn(first)[1]

                def place(v):
                    x, y = turn(v)
                    return x + dx, y + dy

                if all(place(v) == xy for v, xy in anchors.items()):
                    found.add(place(target))
    assert len(found) == 1, found
    return found.pop()


if __name__ == "__main__":
    assert part1(EXAMPLE) == 6
    text = (ROOT / "inputs/day06/puzzle_input.txt").read_text()
    print("side:", layout(parse(text))[0])
    print("part1:", part1(text))
    assert locate(EXAMPLE, {1: (11, 20), 2: (10, 22), 3: (12, 20)}, 7) == (12, 22)
    x, y = locate(text, {1: (47, 30), 2: (29, 59), 3: (56, 35)}, 2026)
    print(f"part2: {x},{y}")
