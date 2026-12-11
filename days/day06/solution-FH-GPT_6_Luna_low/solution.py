"""Solve both parts of the Day 6 airfield-light puzzle."""
from collections import deque
from pathlib import Path
import sys


def read_graph(path: Path) -> dict[str, set[str]]:
    graph: dict[str, set[str]] = {}
    for line in path.read_text().splitlines():
        if not line.strip():
            continue
        light, neighbors = line.split("-", 1)
        graph.setdefault(light, set())
        for neighbor in neighbors.split(","):
            graph[light].add(neighbor)
            graph.setdefault(neighbor, set()).add(light)
    return graph


def distances_from(graph: dict[str, set[str]], start: str) -> dict[str, int]:
    distances = {start: 0}
    queue = deque([start])
    while queue:
        current = queue.popleft()
        for neighbor in graph[current]:
            if neighbor not in distances:
                distances[neighbor] = distances[current] + 1
                queue.append(neighbor)
    if len(distances) != len(graph):
        raise ValueError("The connection graph is not connected")
    return distances


def grid_positions(graph: dict[str, set[str]]) -> dict[str, tuple[int, int]]:
    corners = [light for light, neighbors in graph.items() if len(neighbors) == 2]
    if len(corners) != 4:
        raise ValueError("Expected a square grid with four corners")
    side = round(len(graph) ** 0.5) - 1
    corner_distances = [distances_from(graph, corner) for corner in corners]
    # Any pair of opposite corners is separated by the grid's side length.
    opposite = next(
        (i, j) for i in range(4) for j in range(i + 1, 4)
        if corner_distances[i][corners[j]] == 2 * side
    )
    remaining = [i for i in range(4) if i not in opposite]
    a, b = opposite
    c = next(i for i in remaining if corner_distances[a][corners[i]] == side)
    da, dc = corner_distances[a], corner_distances[c]
    # With a at (0,0), c at (side,0), the two distances determine x and y.
    return {
        light: ((da[light] - dc[light] + side) // 2,
                (da[light] + dc[light] - side) // 2)
        for light in graph
    }


def center_light(graph: dict[str, set[str]]) -> str:
    return min(graph, key=lambda s: max(distances_from(graph, s).values()))


def oriented_coordinates(graph: dict[str, set[str]], target: str) -> tuple[int, int]:
    positions = grid_positions(graph)
    n = round(len(graph) ** 0.5) - 1
    anchors = {"1": (47, 30), "2": (29, 59), "3": (56, 35)}
    # The grid may be rotated or reflected; all are coordinate swaps/flips.
    for swap in (False, True):
        for flip_x in (False, True):
            for flip_y in (False, True):
                def transform(p: tuple[int, int]) -> tuple[int, int]:
                    x, y = p
                    if swap:
                        x, y = y, x
                    if flip_x:
                        x = n - x
                    if flip_y:
                        y = n - y
                    return x, y

                raw = {key: transform(positions[key]) for key in anchors}
                tx = anchors["1"][0] - raw["1"][0]
                ty = anchors["1"][1] - raw["1"][1]
                if all((raw[k][0] + tx, raw[k][1] + ty) == anchors[k] for k in anchors):
                    x, y = transform(positions[target])
                    return x + tx, y + ty
    raise ValueError("The three anchor coordinates do not match this grid")


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("inputs/day06/puzzle_input.txt")
    graph = read_graph(path)
    if len(sys.argv) > 2 and sys.argv[2] == "1":
        print(center_light(graph))
    else:
        print(*oriented_coordinates(graph, "2026"), sep=",")


if __name__ == "__main__":
    main()
