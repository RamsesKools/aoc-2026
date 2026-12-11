from collections import deque
from pathlib import Path


def parse(text: str) -> dict[int, set[int]]:
    graph: dict[int, set[int]] = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        source, destinations = line.split("-", 1)
        node = int(source)
        graph.setdefault(node, set())
        for item in destinations.split(","):
            neighbor = int(item)
            graph[node].add(neighbor)
            graph.setdefault(neighbor, set()).add(node)
    return graph


def distances(graph: dict[int, set[int]], start: int) -> dict[int, int]:
    result = {start: 0}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for neighbor in graph[node]:
            if neighbor not in result:
                result[neighbor] = result[node] + 1
                queue.append(neighbor)
    return result


def center_id(text: str) -> int:
    graph = parse(text)
    side = len(graph) ** 0.5
    if not side.is_integer():
        raise ValueError("The number of lights is not a square")
    side = int(side)
    if side % 2 == 0:
        raise ValueError("This solution expects an odd-sided grid with one center light")

    best_node = None
    best_eccentricity = None
    for node in graph:
        d = distances(graph, node)
        if len(d) != len(graph):
            raise ValueError("The connection graph is disconnected")
        eccentricity = max(d.values())
        if best_eccentricity is None or eccentricity < best_eccentricity:
            best_node, best_eccentricity = node, eccentricity
    return best_node


def coordinates(
    text: str, targets: dict[int, tuple[int, int]], target_id: int = 2026
) -> tuple[int, int]:
    graph = parse(text)
    side = int(len(graph) ** 0.5)
    if side * side != len(graph):
        raise ValueError("The number of lights is not a square")
    width = side - 1
    corners = [node for node, neighbors in graph.items() if len(neighbors) == 2]

    # Use each possible directed edge between adjacent corners as the grid axes.
    # Distances from those corners determine each node's coordinates in that basis.
    for origin in corners:
        from_origin = distances(graph, origin)
        for axis_corner in corners:
            if from_origin.get(axis_corner) != width:
                continue
            from_axis = distances(graph, axis_corner)
            base: dict[int, tuple[int, int]] = {}
            for node in graph:
                u = (from_origin[node] - from_axis[node] + width) // 2
                v = from_origin[node] - u
                base[node] = (u, v)

            for transform in range(8):
                def orient(point: tuple[int, int]) -> tuple[int, int]:
                    u, v = point
                    if transform & 1:
                        u, v = v, u
                    if transform & 2:
                        u = width - u
                    if transform & 4:
                        v = width - v
                    return u, v

                placed = {node: orient(point) for node, point in base.items()}
                x1, y1 = placed[1]
                target_x1, target_y1 = targets[1]
                translation = (target_x1 - x1, target_y1 - y1)
                if all(
                    (placed[node][0] + translation[0], placed[node][1] + translation[1])
                    == target
                    for node, target in targets.items()
                ):
                    x, y = placed[target_id]
                    return x + translation[0], y + translation[1]
    raise ValueError("Could not orient the grid using the anchor lights")


def main() -> None:
    input_path = Path(__file__).parents[3] / "inputs/day06/puzzle_input.txt"
    text = input_path.read_text()
    print(coordinates(text, {1: (47, 30), 2: (29, 59), 3: (56, 35)}))


if __name__ == "__main__":
    example = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3"""
    assert center_id(example) == 6
    assert coordinates(example, {1: (11, 20), 2: (10, 22), 3: (12, 20)}, 7) == (12, 22)
    main()
