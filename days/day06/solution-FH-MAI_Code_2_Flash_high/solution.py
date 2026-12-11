from collections import deque
from pathlib import Path


def graph_from_lines(lines):
    adjacency = {}
    for raw_line in lines:
        line = raw_line.strip()
        if not line:
            continue
        left, right = line.split("-")
        node = int(left)
        adjacency.setdefault(node, set())
        for neighbor in map(int, right.split(",")):
            adjacency.setdefault(neighbor, set())
            adjacency[node].add(neighbor)
            adjacency[neighbor].add(node)
    return adjacency


def bfs(adjacency, source):
    distances = {source: 0}
    queue = deque([source])
    while queue:
        node = queue.popleft()
        for neighbor in adjacency[node]:
            if neighbor not in distances:
                distances[neighbor] = distances[node] + 1
                queue.append(neighbor)
    if len(distances) != len(adjacency):
        raise ValueError("wire grid is disconnected")
    return distances


def middle_light(adjacency):
    eccentricity = {}
    for source in adjacency:
        eccentricity[source] = max(bfs(adjacency, source).values())
    minimum = min(eccentricity.values())
    return [node for node, value in eccentricity.items() if value == minimum]


def grid_coordinates(adjacency):
    corners = [node for node, neighbors in adjacency.items() if len(neighbors) == 2]
    if len(corners) != 4:
        raise ValueError("grid does not have exactly four corners")

    for corner in corners:
        distances = bfs(adjacency, corner)
        opposite = max(corners, key=lambda node: distances[node])
        side_size = distances[opposite] // 2
        if not side_size:
            continue
        adjacent = [node for node in corners if node != corner and node != opposite
                    and distances[node] == side_size]
        if len(adjacent) != 2:
            continue
        horizontal, vertical = adjacent
        dh = bfs(adjacency, horizontal)
        dv = bfs(adjacency, vertical)

        coordinates = {}
        valid = True
        for node in adjacency:
            dc = distances[node]
            x_num = dc - dh[node] + side_size
            y_num = dc - dv[node] + side_size
            if x_num % 2 or y_num % 2:
                valid = False
                break
            coordinates[node] = (x_num // 2, y_num // 2)

        if not valid:
            continue
        if len(set(coordinates.values())) != len(adjacency):
            continue

        xs = {x for x, y in coordinates.values()}
        ys = {y for x, y in coordinates.values()}
        if len(xs) * len(ys) != len(adjacency):
            continue

        valid = True
        for node, neighbors in adjacency.items():
            x, y = coordinates[node]
            for neighbor in neighbors:
                nx, ny = coordinates[neighbor]
                if abs(nx - x) + abs(ny - y) != 1:
                    valid = False
                    break
            if not valid:
                break
        if valid:
            return coordinates

    raise ValueError("could not reconstruct a square grid")


def transform_positions(coordinates, anchors, targets):
    # Enumerate all rotations/reflections of the square, with translation.
    for swap in (False, True):
        for sx in (-1, 1):
            for sy in (-1, 1):
                def oriented(point):
                    x, y = point
                    if swap:
                        x, y = y, x
                    return (sx * x, sy * y)

                anchor_id = anchors[0]
                anchor_target = targets[0]
                qx, qy = oriented(coordinates[anchor_id])
                tx = anchor_target[0] - qx
                ty = anchor_target[1] - qy

                def transform(point):
                    x, y = oriented(point)
                    return (x + tx, y + ty)

                if all(transform(coordinates[node]) == target
                       for node, target in zip(anchors, targets)):
                    return transform
    return None


def test_example():
    example = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""
    adjacency = graph_from_lines(example.splitlines())
    assert middle_light(adjacency) == [6]

    coordinates = grid_coordinates(adjacency)
    transform = transform_positions(
        coordinates,
        (1, 2, 3),
        ((11, 20), (10, 22), (12, 20)),
    )
    assert transform is not None
    assert transform(coordinates[7]) == (12, 22)


def main():
    test_example()
    input_path = Path("inputs/day06/puzzle_input.txt")
    adjacency = graph_from_lines(input_path.read_text().splitlines())

    if middle_light(adjacency) != [1347]:
        raise AssertionError("Part One answer differs from the submitted result")

    coordinates = grid_coordinates(adjacency)
    transform = transform_positions(
        coordinates,
        (1, 2, 3),
        ((47, 30), (29, 59), (56, 35)),
    )
    if transform is None:
        raise ValueError("no grid orientation matches the three anchors")

    if 2026 not in coordinates:
        raise ValueError("light 2026 is missing from the grid")
    print(transform(coordinates[2026]))


if __name__ == "__main__":
    main()
