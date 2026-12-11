from collections import defaultdict, deque
from math import isqrt
from pathlib import Path


INPUT = Path(__file__).resolve().parents[3] / "inputs/day06/puzzle_input.txt"


def parse(text: str) -> dict[int, set[int]]:
    graph = defaultdict(set)
    for line in text.splitlines():
        if not line.strip():
            continue
        source, targets = line.split("-")
        source = int(source)
        for target in targets.split(","):
            target = int(target)
            graph[source].add(target)
            graph[target].add(source)
    return dict(graph)


def distances(graph: dict[int, set[int]], start: int) -> dict[int, int]:
    distance = {start: 0}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for neighbor in graph[node]:
            if neighbor not in distance:
                distance[neighbor] = distance[node] + 1
                queue.append(neighbor)
    return distance


def solve(text: str) -> int:
    graph = parse(text)
    side = isqrt(len(graph))
    if side < 3 or side % 2 == 0 or side * side != len(graph):
        raise ValueError("Expected an odd square grid of at least 3 by 3")
    corners = [node for node, neighbors in graph.items() if len(neighbors) == 2]
    if len(corners) != 4:
        raise ValueError("Expected exactly four corners")
    corner_distances = [distances(graph, corner) for corner in corners]
    if any(len(distance) != len(graph) for distance in corner_distances):
        raise ValueError("Grid is not connected")
    centers = [node for node in graph if all(distance[node] == side - 1 for distance in corner_distances)]
    if len(centers) != 1:
        raise ValueError("Expected exactly one center")
    return centers[0]


def grid_coordinates(graph: dict[int, set[int]]) -> dict[int, tuple[int, int]]:
    side = isqrt(len(graph))
    if side < 2 or side * side != len(graph):
        raise ValueError("Expected a square grid")
    corners = [node for node, neighbors in graph.items() if len(neighbors) == 2]
    if len(corners) != 4:
        raise ValueError("Expected four corners")
    origin_dist = distances(graph, corners[0])
    adjacent = [corner for corner in corners if origin_dist[corner] == side - 1]
    if len(adjacent) != 2 or len(origin_dist) != len(graph):
        raise ValueError("Invalid square grid")
    adjacent_dist = distances(graph, adjacent[0])
    coords = {}
    for node, dist in origin_dist.items():
        numerator = dist - adjacent_dist[node] + side - 1
        if numerator % 2:
            raise ValueError("Invalid square grid distances")
        x = numerator // 2
        coords[node] = (x, dist - x)
    if (len(set(coords.values())) != len(graph)
        or any(not (0 <= x < side and 0 <= y < side) for x, y in coords.values())
        or any(abs(coords[node][0] - coords[other][0]) + abs(coords[node][1] - coords[other][1]) != 1
               for node, neighbors in graph.items() for other in neighbors)):
        raise ValueError("Connections do not form a square grid")
    return coords


def solve_part2(text: str, anchors: dict[int, tuple[int, int]], target: int) -> tuple[int, int]:
    coords = grid_coordinates(parse(text))
    reference = next(iter(anchors))
    matches = []
    for swap in (False, True):
        for sx in (-1, 1):
            for sy in (-1, 1):
                def transform(point):
                    x, y = point
                    if swap:
                        x, y = y, x
                    return sx * x, sy * y

                rx, ry = transform(coords[reference])
                dx, dy = anchors[reference][0] - rx, anchors[reference][1] - ry
                def positioned(node):
                    x, y = transform(coords[node])
                    return x + dx, y + dy

                if all(positioned(node) == point for node, point in anchors.items()):
                    matches.append(positioned(target))
    if len(matches) != 1:
        raise ValueError(f"Expected a unique orientation, found {len(matches)}")
    return matches[0]


def main() -> None:
    text = INPUT.read_text()
    print(f"Part 1: {solve(text)}")
    x, y = solve_part2(text, {1: (47, 30), 2: (29, 59), 3: (56, 35)}, 2026)
    print(f"Part 2: {x},{y}")


if __name__ == "__main__":
    main()
