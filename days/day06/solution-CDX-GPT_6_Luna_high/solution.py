from collections import deque
from math import isqrt
from pathlib import Path

EXAMPLE = """\
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""

EXAMPLE_LANDMARKS = {1: (11, 20), 2: (10, 22), 3: (12, 20)}


def parse_graph(text: str) -> dict[int, set[int]]:
    graph: dict[int, set[int]] = {}
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        source_text, neighbors_text = line.split("-", 1)
        source = int(source_text)
        graph.setdefault(source, set())
        for neighbor_text in neighbors_text.split(","):
            neighbor = int(neighbor_text)
            graph.setdefault(neighbor, set())
            graph[source].add(neighbor)
            graph[neighbor].add(source)
    return graph


def find_middle_light(text: str) -> int:
    graph = parse_graph(text)
    best_eccentricity: int | None = None
    middle_lights: list[int] = []

    for start in graph:
        distances = {start: 0}
        queue = deque([start])
        while queue:
            current = queue.popleft()
            for neighbor in graph[current]:
                if neighbor not in distances:
                    distances[neighbor] = distances[current] + 1
                    queue.append(neighbor)

        if len(distances) != len(graph):
            raise ValueError("The light grid is not connected")

        eccentricity = max(distances.values())
        if best_eccentricity is None or eccentricity < best_eccentricity:
            best_eccentricity = eccentricity
            middle_lights = [start]
        elif eccentricity == best_eccentricity:
            middle_lights.append(start)

    if len(middle_lights) != 1:
        raise ValueError(f"Expected one middle light, found {middle_lights}")
    return middle_lights[0]


def distances_from(graph: dict[int, set[int]], start: int) -> dict[int, int]:
    distances = {start: 0}
    queue = deque([start])
    while queue:
        current = queue.popleft()
        for neighbor in graph[current]:
            if neighbor not in distances:
                distances[neighbor] = distances[current] + 1
                queue.append(neighbor)
    if len(distances) != len(graph):
        raise ValueError("The light grid is not connected")
    return distances


def grid_coordinates(graph: dict[int, set[int]]) -> dict[int, tuple[int, int]]:
    side = isqrt(len(graph))
    if side * side != len(graph):
        raise ValueError("The number of lights is not a square")

    corners = [light for light, neighbors in graph.items() if len(neighbors) == 2]
    if len(corners) != 4:
        raise ValueError(f"Expected four grid corners, found {len(corners)}")

    origin = corners[0]
    from_origin = distances_from(graph, origin)
    farthest = max(from_origin[corner] for corner in corners)
    opposite = next(corner for corner in corners if from_origin[corner] == farthest)
    adjacent = [corner for corner in corners if corner not in (origin, opposite)]
    if len(adjacent) != 2 or farthest != 2 * (side - 1):
        raise ValueError("The corner distances do not describe a square grid")

    from_x_corner = distances_from(graph, adjacent[0])
    from_y_corner = distances_from(graph, adjacent[1])
    span = side - 1
    coordinates = {
        light: (
            (from_origin[light] - from_x_corner[light] + span) // 2,
            (from_origin[light] - from_y_corner[light] + span) // 2,
        )
        for light in graph
    }

    if len(set(coordinates.values())) != len(graph):
        raise ValueError("The graph did not produce unique grid coordinates")
    if any(not (0 <= x < side and 0 <= y < side) for x, y in coordinates.values()):
        raise ValueError("A light falls outside the reconstructed grid")
    if any(
        abs(coordinates[a][0] - coordinates[b][0])
        + abs(coordinates[a][1] - coordinates[b][1])
        != 1
        for a, neighbors in graph.items()
        for b in neighbors
    ):
        raise ValueError("A wire does not connect orthogonally adjacent lights")
    return coordinates


def transform(
    point: tuple[int, int], orientation: tuple[bool, int, int]
) -> tuple[int, int]:
    x, y = point
    swap, x_sign, y_sign = orientation
    if swap:
        x, y = y, x
    return x_sign * x, y_sign * y


def orient_grid(
    graph: dict[int, set[int]], landmarks: dict[int, tuple[int, int]]
) -> dict[int, tuple[int, int]]:
    local = grid_coordinates(graph)
    anchor = next(iter(landmarks))
    if any(light not in local for light in landmarks):
        raise ValueError("A landmark light is missing from the graph")

    orientations = [
        (swap, x_sign, y_sign)
        for swap in (False, True)
        for x_sign in (-1, 1)
        for y_sign in (-1, 1)
    ]
    matching = [
        orientation
        for orientation in orientations
        if all(
            transform(
                (
                    local[light][0] - local[anchor][0],
                    local[light][1] - local[anchor][1],
                ),
                orientation,
            )
            == (
                position[0] - landmarks[anchor][0],
                position[1] - landmarks[anchor][1],
            )
            for light, position in landmarks.items()
        )
    ]
    if len(matching) != 1:
        raise ValueError(f"Expected one grid orientation, found {len(matching)}")

    orientation = matching[0]
    return {
        light: (
            landmarks[anchor][0]
            + transform(
                (position[0] - local[anchor][0], position[1] - local[anchor][1]),
                orientation,
            )[0],
            landmarks[anchor][1]
            + transform(
                (position[0] - local[anchor][0], position[1] - local[anchor][1]),
                orientation,
            )[1],
        )
        for light, position in local.items()
    }


def main() -> None:
    assert find_middle_light(EXAMPLE) == 6
    input_path = Path(__file__).parents[3] / "inputs/day06/puzzle_input.txt"
    input_text = input_path.read_text()

    example_positions = orient_grid(parse_graph(EXAMPLE), EXAMPLE_LANDMARKS)
    assert example_positions[7] == (12, 22)

    graph = parse_graph(input_text)
    positions = orient_grid(graph, {1: (47, 30), 2: (29, 59), 3: (56, 35)})
    print(f"Part One: {find_middle_light(input_text)}")
    print(f"Part Two: {positions[2026][0]},{positions[2026][1]}")


if __name__ == "__main__":
    main()
