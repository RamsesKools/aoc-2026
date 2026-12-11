from collections import defaultdict, deque
from itertools import permutations, product
from pathlib import Path


def parse(text):
    graph = defaultdict(set)
    for line in text.splitlines():
        source, targets = line.split('-')
        source = int(source)
        for target in map(int, targets.split(',')):
            graph[source].add(target)
            graph[target].add(source)
    return graph


def distances(graph, start):
    distance = {start: 0}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for neighbor in graph[node]:
            if neighbor not in distance:
                distance[neighbor] = distance[node] + 1
                queue.append(neighbor)
    return distance


def part1(graph):
    corners = [node for node in graph if len(graph[node]) == 2]
    assert len(corners) == 4
    # Three corners suffice: their pairwise distance equalities force both
    # coordinates to be halfway across the grid.
    first, second, third = [distances(graph, node) for node in corners[:3]]
    center, = (node for node in graph if first[node] == second[node] == third[node])
    return center


def part2(graph, anchors, target):
    corners = [node for node in graph if len(graph[node]) == 2]
    origin = corners[0]
    first = distances(graph, origin)
    adjacent = min(corners[1:], key=first.__getitem__)
    side = first[adjacent]
    second = distances(graph, adjacent)

    def coordinates(node):
        # The distances are x + y and side - x + y.
        x = (first[node] - second[node] + side) // 2
        return x, first[node] - x

    anchor, expected = next(iter(anchors.items()))
    matches = []
    for axes in permutations(range(2)):
        for signs in product((-1, 1), repeat=2):
            def orient(node):
                point = coordinates(node)
                return tuple(sign * point[axis] for axis, sign in zip(axes, signs))

            offset = tuple(a - b for a, b in zip(expected, orient(anchor)))

            def place(node):
                return tuple(a + b for a, b in zip(orient(node), offset))

            if all(place(node) == point for node, point in anchors.items()):
                matches.append(place(target))
    answer, = matches
    return answer


if __name__ == '__main__':
    example = Path('days/day06/part1.md').read_text().split('```text\n')[1].split('```')[0]
    assert part1(parse(example)) == 6
    assert part2(parse(example), {1: (11, 20), 2: (10, 22), 3: (12, 20)}, 7) == (12, 22)
    graph = parse(Path('inputs/day06/puzzle_input.txt').read_text())
    print(part1(graph))
    x, y = part2(graph, {1: (47, 30), 2: (29, 59), 3: (56, 35)}, 2026)
    print(f'{x},{y}')
