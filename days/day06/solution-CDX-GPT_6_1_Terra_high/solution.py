from collections import defaultdict, deque
from math import isqrt
from pathlib import Path
import sys


def parse(text: str) -> dict[str, set[str]]:
    graph: dict[str, set[str]] = defaultdict(set)
    for line in text.splitlines():
        if not line.strip():
            continue
        light, neighbors = line.strip().split("-")
        for neighbor in neighbors.split(","):
            graph[light].add(neighbor)
            graph[neighbor].add(light)
    return graph


def distances(graph: dict[str, set[str]], start: str) -> dict[str, int]:
    result = {start: 0}
    queue = deque([start])
    while queue:
        light = queue.popleft()
        for neighbor in graph[light]:
            if neighbor not in result:
                result[neighbor] = result[light] + 1
                queue.append(neighbor)
    return result


def find_center(text: str) -> str:
    graph = parse(text)
    side = isqrt(len(graph))
    if side * side != len(graph) or side % 2 == 0 or side < 3:
        raise ValueError("Expected an odd square grid of side at least 3")

    corners = [light for light, neighbors in graph.items() if len(neighbors) == 2]
    if len(corners) != 4:
        raise ValueError("Expected four corners")
    corner_distances = [distances(graph, corner) for corner in corners]
    if any(len(distance) != len(graph) for distance in corner_distances):
        raise ValueError("Grid is disconnected")

    candidates = [
        light
        for light in graph
        if all(distance[light] == side - 1 for distance in corner_distances)
    ]
    if len(candidates) != 1:
        raise ValueError(f"Expected one center, found {len(candidates)}")
    return candidates[0]


def find_coordinates(
    text: str, anchors: dict[str, tuple[int, int]], target: str
) -> tuple[int, int]:
    graph = parse(text)
    side = isqrt(len(graph))
    if side * side != len(graph) or side < 3:
        raise ValueError("Expected a square grid of side at least 3")
    corners = [light for light, neighbors in graph.items() if len(neighbors) == 2]
    if len(corners) != 4:
        raise ValueError("Expected four corners")

    # Choose an arbitrary corner and an adjacent corner as coordinate references.
    from_first = distances(graph, corners[0])
    adjacent = [corner for corner in corners[1:] if from_first[corner] == side - 1]
    if len(adjacent) != 2 or len(from_first) != len(graph):
        raise ValueError("Corners do not form a connected square grid")
    from_second = distances(graph, adjacent[0])

    positions = {}
    for light in graph:
        x_twice = from_first[light] - from_second[light] + side - 1
        if x_twice % 2:
            raise ValueError("Invalid grid distances")
        x = x_twice // 2
        y = from_first[light] - x
        if not (0 <= x < side and 0 <= y < side):
            raise ValueError("Grid coordinate outside bounds")
        positions[light] = (x, y)
    if len(set(positions.values())) != len(graph):
        raise ValueError("Grid coordinates are not unique")

    first_anchor = next(iter(anchors))
    matches = []
    for swap in (False, True):
        for x_sign in (-1, 1):
            for y_sign in (-1, 1):
                def transform(point: tuple[int, int]) -> tuple[int, int]:
                    x, y = point[::-1] if swap else point
                    return x_sign * x, y_sign * y

                first_x, first_y = transform(positions[first_anchor])
                anchor_x, anchor_y = anchors[first_anchor]
                dx, dy = anchor_x - first_x, anchor_y - first_y
                if all(
                    (x + dx, y + dy) == expected
                    for light, expected in anchors.items()
                    for x, y in [transform(positions[light])]
                ):
                    x, y = transform(positions[target])
                    matches.append((x + dx, y + dy))
    if len(matches) != 1:
        raise ValueError(f"Expected one grid orientation, found {len(matches)}")
    return matches[0]


if __name__ == "__main__":
    default_input = Path(__file__).resolve().parents[3] / "inputs/day06/puzzle_input.txt"
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else default_input
    text = input_path.read_text()
    print(f"Part 1: {find_center(text)}")
    x, y = find_coordinates(text, {"1": (47, 30), "2": (29, 59), "3": (56, 35)}, "2026")
    print(f"Part 2: {x},{y}")
