from collections import defaultdict, deque
from math import isqrt
from pathlib import Path


def parse(text: str):
    graph = defaultdict(set)
    for line in text.splitlines():
        light, neighbors = line.split("-")
        for neighbor in neighbors.split(","):
            graph[light].add(neighbor)
            graph[neighbor].add(light)
    return graph


def distances_from(graph, start):
    distances = {start: 0}
    queue = deque([start])
    while queue:
        current = queue.popleft()
        for neighbor in graph[current]:
            if neighbor not in distances:
                distances[neighbor] = distances[current] + 1
                queue.append(neighbor)
    return distances


def solve(text: str) -> str:
    graph = parse(text)
    side = isqrt(len(graph))
    if side * side != len(graph) or side % 2 != 1:
        raise ValueError("Expected an odd-sized square grid")
    corners = [light for light, neighbors in graph.items() if len(neighbors) == 2]
    if len(corners) != 4:
        raise ValueError("Expected four corners")

    candidates = set(graph)
    for corner in corners:
        distances = distances_from(graph, corner)
        candidates.intersection_update(
            light for light, distance in distances.items() if distance == side - 1
        )
    if len(candidates) != 1:
        raise ValueError("Expected one middle light")
    return candidates.pop()


def solve_part2(text: str, anchors: dict[str, tuple[int, int]], target: str) -> tuple[int, int]:
    graph = parse(text)
    side = isqrt(len(graph))
    corners = [light for light, neighbors in graph.items() if len(neighbors) == 2]
    origin = corners[0]
    d0 = distances_from(graph, origin)
    adjacent = next(corner for corner in corners if d0[corner] == side - 1)
    d1 = distances_from(graph, adjacent)
    positions = {}
    for light in graph:
        x = (d0[light] - d1[light] + side - 1) // 2
        positions[light] = (x, d0[light] - x)

    # The possible orientations are axis swaps and independent sign changes.
    for swap in (False, True):
        for sx in (-1, 1):
            for sy in (-1, 1):
                def orient(point):
                    x, y = point
                    if swap:
                        x, y = y, x
                    return sx * x, sy * y

                first = next(iter(anchors))
                ax, ay = orient(positions[first])
                dx, dy = anchors[first][0] - ax, anchors[first][1] - ay
                if all(
                    (orient(positions[light])[0] + dx, orient(positions[light])[1] + dy)
                    == expected
                    for light, expected in anchors.items()
                ):
                    x, y = orient(positions[target])
                    return x + dx, y + dy
    raise ValueError("No orientation matches the given coordinates")


if __name__ == "__main__":
    input_path = Path(__file__).resolve().parents[3] / "inputs/day06/puzzle_input.txt"
    text = input_path.read_text()
    print("Part 1:", solve(text))
    x, y = solve_part2(text, {"1": (47, 30), "2": (29, 59), "3": (56, 35)}, "2026")
    print(f"Part 2: {x},{y}")
