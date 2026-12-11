from collections import defaultdict, deque
from itertools import product
from pathlib import Path


def parse_graph(text):
    graph = defaultdict(set)
    for line in text.splitlines():
        if not line.strip():
            continue
        source, destinations = line.split("-", 1)
        source = int(source)
        graph[source]  # Include lights with no listed connections.
        for destination in map(int, destinations.split(",")):
            graph[source].add(destination)
            graph[destination].add(source)
    return graph


def distances_from(graph, start):
    distances = {start: 0}
    queue = deque([start])
    while queue:
        light = queue.popleft()
        for neighbor in graph[light]:
            if neighbor not in distances:
                distances[neighbor] = distances[light] + 1
                queue.append(neighbor)
    if len(distances) != len(graph):
        raise ValueError("The light graph is not connected")
    return distances


def center_light(graph):
    """Return the vertex with the smallest maximum shortest-path distance."""
    best_light = None
    best_eccentricity = float("inf")
    for start in graph:
        eccentricity = max(distances_from(graph, start).values())
        if eccentricity < best_eccentricity:
            best_light = start
            best_eccentricity = eccentricity
    return best_light


def grid_positions(graph):
    """Assign local integer (x, y) positions using distances to three corners."""
    corners = [light for light, neighbors in graph.items() if len(neighbors) == 2]
    if len(corners) != 4:
        raise ValueError("Expected a square grid with four corners")

    origin = corners[0]
    from_origin = distances_from(graph, origin)
    adjacent_corners = [corner for corner in corners if from_origin[corner] * 2 == max(from_origin.values())]
    if len(adjacent_corners) != 2:
        raise ValueError("Could not identify the two adjacent grid corners")
    x_corner, y_corner = adjacent_corners
    from_x_corner = distances_from(graph, x_corner)
    from_y_corner = distances_from(graph, y_corner)
    side = from_origin[adjacent_corners[0]]

    # In a square grid, each distance is the sum of the two relevant
    # coordinate offsets. Subtracting distances recovers each coordinate.
    return {
        light: (
            (from_origin[light] - from_x_corner[light] + side) // 2,
            (from_origin[light] - from_y_corner[light] + side) // 2,
        )
        for light in graph
    }


def oriented_coordinate(graph, light, anchors):
    """Map a light's local grid position to coordinates set by three anchors."""
    positions = grid_positions(graph)
    anchor_ids = list(anchors)
    first, second, third = anchor_ids
    p0, p1, p2 = (positions[anchor] for anchor in anchor_ids)
    q0, q1, q2 = (anchors[anchor] for anchor in anchor_ids)

    # Grid orientation can only rotate or reflect the two square-grid axes.
    transforms = []
    for swap in (False, True):
        for sx, sy in product((-1, 1), repeat=2):
            transforms.append((swap, sx, sy))

    def transform(delta, spec):
        swap, sx, sy = spec
        x, y = delta
        if swap:
            x, y = y, x
        return sx * x, sy * y

    position_deltas = ((p1[0] - p0[0], p1[1] - p0[1]),
                       (p2[0] - p0[0], p2[1] - p0[1]))
    coordinate_deltas = ((q1[0] - q0[0], q1[1] - q0[1]),
                         (q2[0] - q0[0], q2[1] - q0[1]))
    valid = [spec for spec in transforms if all(
        transform(dp, spec) == dq
        for dp, dq in zip(position_deltas, coordinate_deltas)
    )]
    if len(valid) != 1:
        raise ValueError("The anchor coordinates do not define a unique grid orientation")

    px, py = positions[light]
    dx, dy = transform((px - p0[0], py - p0[1]), valid[0])
    return q0[0] + dx, q0[1] + dy


def main():
    root = Path(__file__).resolve().parents[3]
    graph = parse_graph((root / "inputs/day06/puzzle_input.txt").read_text())
    anchors = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
    print(*oriented_coordinate(graph, 2026, anchors), sep=",")


if __name__ == "__main__":
    main()
