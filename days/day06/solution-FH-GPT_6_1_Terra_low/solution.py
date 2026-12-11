from collections import defaultdict, deque
from math import isqrt
from pathlib import Path


def distances(graph, start):
    result = {start: 0}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for neighbor in graph[node]:
            if neighbor not in result:
                result[neighbor] = result[node] + 1
                queue.append(neighbor)
    return result


def grid(text):
    graph = defaultdict(set)
    for line in text.splitlines():
        if not line.strip():
            continue
        source, targets = line.split('-')
        for target in targets.split(','):
            graph[source].add(target)
            graph[target].add(source)
    size = isqrt(len(graph))
    assert size * size == len(graph) and size > 1
    corners = [node for node, neighbors in graph.items() if len(neighbors) == 2]
    assert len(corners) == 4
    a = distances(graph, corners[0])
    b = distances(graph, next(c for c in corners if a[c] == size - 1))
    coordinates = {}
    for node in graph:
        x = (a[node] - b[node] + size - 1) // 2
        coordinates[node] = (x, a[node] - x)
    assert len(set(coordinates.values())) == size * size
    assert all(abs(coordinates[u][0] - coordinates[v][0]) + abs(coordinates[u][1] - coordinates[v][1]) == 1 for u in graph for v in graph[u])
    return size, coordinates


def orient(coordinates, anchors, target):
    matches = []
    for swap in (False, True):
        for sx in (-1, 1):
            for sy in (-1, 1):
                def transform(point):
                    x, y = point
                    if swap:
                        x, y = y, x
                    return sx * x, sy * y
                first = next(iter(anchors))
                x, y = transform(coordinates[first])
                dx, dy = anchors[first][0] - x, anchors[first][1] - y
                def positioned(node):
                    x, y = transform(coordinates[node])
                    return x + dx, y + dy
                if all(positioned(node) == point for node, point in anchors.items()):
                    matches.append(positioned(target))
    assert len(matches) == 1
    return matches[0]


if __name__ == '__main__':
    example = '''7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3'''
    size, coords = grid(example)
    assert [node for node, p in coords.items() if p == (size // 2, size // 2)] == ['6']
    assert orient(coords, {'1': (11, 20), '2': (10, 22), '3': (12, 20)}, '7') == (12, 22)
    size, coords = grid(Path('inputs/day06/puzzle_input.txt').read_text())
    print('Part 1:', next(node for node, p in coords.items() if p == (size // 2, size // 2)))
    x, y = orient(coords, {'1': (47, 30), '2': (29, 59), '3': (56, 35)}, '2026')
    print(f'Part 2: {x},{y}')
