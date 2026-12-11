from collections import defaultdict, deque
from pathlib import Path


Graph = dict[int, set[int]]
Point = tuple[int, int]
ANCHORS = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
INPUT_PATH = Path(__file__).resolve().parents[3] / "inputs/day06/puzzle_input.txt"


def parse_manual(text: str) -> Graph:
    graph: Graph = defaultdict(set)
    for line in text.splitlines():
        if not line.strip():
            continue
        source, targets = line.split("-")
        light = int(source)
        for neighbor in map(int, targets.split(",")):
            graph[light].add(neighbor)
            graph[neighbor].add(light)
    return graph


def distances(graph: Graph, start: int) -> dict[int, int]:
    distance = {start: 0}
    queue = deque([start])
    while queue:
        light = queue.popleft()
        for neighbor in graph[light]:
            if neighbor not in distance:
                distance[neighbor] = distance[light] + 1
                queue.append(neighbor)
    return distance


def corner_distances(graph: Graph) -> dict[int, dict[int, int]]:
    return {
        light: distances(graph, light)
        for light, neighbors in graph.items()
        if len(neighbors) == 2
    }


def part1(graph: Graph) -> int:
    from_corners = corner_distances(graph).values()
    # Distances to the corners are Manhattan distances. Equating the distances
    # to adjacent corners on each axis fixes both coordinates at the midpoint.
    (center,) = (
        light for light in graph if len({d[light] for d in from_corners}) == 1
    )
    return center


def relative_position(distance: int, x_corner_distance: int, span: int) -> Point:
    # The distances from (0, 0) and (span, 0) are x+y and span-x+y.
    x = (span + distance - x_corner_distance) // 2
    return x, distance - x


def part2(graph: Graph, anchors: dict[int, Point], target: int) -> Point:
    by_corner = corner_distances(graph)
    reference, (reference_x, reference_y) = next(iter(anchors.items()))
    matches = []

    # Each origin has two adjacent corners that can define the positive x-axis.
    for origin, d0 in by_corner.items():
        span = min(d0[corner] for corner in by_corner if corner != origin)
        for corner, dx in by_corner.items():
            if d0[corner] != span:
                continue

            x, y = relative_position(d0[reference], dx[reference], span)
            offset_x, offset_y = reference_x - x, reference_y - y
            for light, expected in anchors.items():
                x, y = relative_position(d0[light], dx[light], span)
                if (x + offset_x, y + offset_y) != expected:
                    break
            else:
                x, y = relative_position(d0[target], dx[target], span)
                matches.append((x + offset_x, y + offset_y))

    (position,) = matches
    return position


if __name__ == "__main__":
    graph = parse_manual(INPUT_PATH.read_text())
    print(part1(graph))
    x, y = part2(graph, ANCHORS, 2026)
    print(f"{x},{y}")
