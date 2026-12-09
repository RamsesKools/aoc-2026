from collections import defaultdict, deque
from pathlib import Path
from math import isqrt


def parse_manual(text):
    adj = defaultdict(set)
    for line in text.splitlines():
        if not line.strip():
            continue
        left, right = line.strip().split('-', 1)
        light = int(left)
        adj.setdefault(light, set())
        if right:
            for neighbor in right.split(','):
                neighbor = int(neighbor.strip())
                adj[light].add(neighbor)
                adj[neighbor].add(light)
    return adj


def distances(adj, start):
    result = {start: 0}
    queue = deque([start])
    while queue:
        light = queue.popleft()
        for neighbor in adj[light]:
            if neighbor not in result:
                result[neighbor] = result[light] + 1
                queue.append(neighbor)
    return result


def find_middle(adj):
    eccentricities = {light: max(distances(adj, light).values()) for light in adj}
    minimum = min(eccentricities.values())
    candidates = [light for light, value in eccentricities.items() if value == minimum]
    if len(candidates) != 1:
        raise ValueError(f"expected one middle light, found {candidates}")
    return candidates[0]


def find_coordinates(adj, anchors):
    size = isqrt(len(adj))
    if size * size != len(adj):
        raise ValueError("the lighting grid is not square")

    corners = [light for light, neighbors in adj.items() if len(neighbors) == 2]
    corner_distances = {corner: distances(adj, corner) for corner in corners}

    solutions = set()
    for corner_a in corners:
        for corner_b in corners:
            if corner_a >= corner_b:
                continue
            if corner_distances[corner_a][corner_b] != size - 1:
                continue

            lattice = {}
            valid = True
            for light in adj:
                da = corner_distances[corner_a][light]
                db = corner_distances[corner_b][light]
                row = (da - db + size - 1) // 2
                column = (da + db - size + 1) // 2
                if not (0 <= row < size and 0 <= column < size):
                    valid = False
                    break
                lattice[light] = (row, column)

            if not valid or len(set(lattice.values())) != len(adj):
                continue

            for sx in (-1, 1):
                for sy in (-1, 1):
                    for swapped in (False, True):
                        def transform(point):
                            row, column = point
                            return (sx * column, sy * row) if swapped else (sx * row, sy * column)

                        transformed = {light: transform(point) for light, point in lattice.items()}
                        anchor_1 = transformed[1]
                        actual = {
                            light: (
                                anchors[1][0] + point[0] - anchor_1[0],
                                anchors[1][1] + point[1] - anchor_1[1],
                            )
                            for light, point in transformed.items()
                        }
                        if all(actual[light] == point for light, point in anchors.items()):
                            solutions.add(tuple(actual[light] for light in sorted(actual)))

    return solutions


def main():
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day06" / "puzzle_input.txt"
    adj = parse_manual(input_path.read_text())

    example = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""
    example_adj = parse_manual(example)
    assert find_middle(example_adj) == 6

    example_anchors = {1: (11, 20), 2: (10, 22), 3: (12, 20)}
    example_solutions = find_coordinates(example_adj, example_anchors)
    example_positions = {light: next(position for light, position in []) for light in ()}

    # Recover the example's target coordinate directly through the same isometry.
    def positioned_target(adj, anchors, target):
        size = isqrt(len(adj))
        corners = [light for light, neighbors in adj.items() if len(neighbors) == 2]
        corner_distances = {corner: distances(adj, corner) for corner in corners}
        for a in corners:
            for b in corners:
                if a >= b or corner_distances[a][b] != size - 1:
                    continue
                lattice = {}
                for light in adj:
                    da, db = corner_distances[a][light], corner_distances[b][light]
                    lattice[light] = ((da - db + size - 1) // 2, (da + db - size + 1) // 2)
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        for swapped in (False, True):
                            transformed = {}
                            for light, (row, column) in lattice.items():
                                transformed[light] = (sx * column, sy * row) if swapped else (sx * row, sy * column)
                            p1 = transformed[1]
                            actual = {light: (anchors[1][0] + point[0] - p1[0], anchors[1][1] + point[1] - p1[1]) for light, point in transformed.items()}
                            if all(actual[light] == point for light, point in anchors.items()):
                                return actual[target]
        raise AssertionError("no example orientation found")

    assert positioned_target(example_adj, example_anchors, 7) == (12, 22)

    print("Part 1:", find_middle(adj))
    anchors = {1: (47, 30), 2: (29, 59), 3: (56, 35)}

    size = isqrt(len(adj))
    corners = [light for light, neighbors in adj.items() if len(neighbors) == 2]
    corner_distances = {corner: distances(adj, corner) for corner in corners}
    targets = set()
    for a in corners:
        for b in corners:
            if a >= b or corner_distances[a][b] != size - 1:
                continue
            lattice = {}
            for light in adj:
                da, db = corner_distances[a][light], corner_distances[b][light]
                lattice[light] = ((da - db + size - 1) // 2, (da + db - size + 1) // 2)
            if len(set(lattice.values())) != len(adj):
                continue
            for sx in (-1, 1):
                for sy in (-1, 1):
                    for swapped in (False, True):
                        transformed = {}
                        for light, (row, column) in lattice.items():
                            transformed[light] = (sx * column, sy * row) if swapped else (sx * row, sy * column)
                        p1 = transformed[1]
                        actual = {light: (anchors[1][0] + point[0] - p1[0], anchors[1][1] + point[1] - p1[1]) for light, point in transformed.items()}
                        if all(actual[light] == point for light, point in anchors.items()):
                            targets.add(actual[2026])

    if len(targets) != 1:
        raise ValueError(f"expected one coordinate for light 2026, found {targets}")
    print("Part 2:", next(iter(targets)))


if __name__ == "__main__":
    main()
