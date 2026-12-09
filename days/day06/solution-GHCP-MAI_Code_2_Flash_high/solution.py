from collections import deque
from fractions import Fraction
from pathlib import Path


def parse_manual(text):
    adjacency = {}

    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue

        left, right = line.split("-", 1)
        light = int(left)
        adjacency.setdefault(light, set())

        for neighbor_text in right.split(","):
            neighbor = int(neighbor_text)
            adjacency.setdefault(neighbor, set())
            adjacency[light].add(neighbor)
            adjacency[neighbor].add(light)

    return adjacency


def distances(adjacency, start):
    distance = {start: 0}
    queue = deque([start])

    while queue:
        light = queue.popleft()
        for neighbor in adjacency[light]:
            if neighbor not in distance:
                distance[neighbor] = distance[light] + 1
                queue.append(neighbor)

    return distance


def eccentricity(adjacency, start):
    return max(distances(adjacency, start).values())


def find_middle_light(adjacency):
    eccentricities = {
        light: eccentricity(adjacency, light)
        for light in adjacency
    }
    minimum = min(eccentricities.values())
    middle_lights = [
        light
        for light, value in eccentricities.items()
        if value == minimum
    ]

    if len(middle_lights) != 1:
        raise ValueError(f"expected one middle light, found {middle_lights}")

    return middle_lights[0]


def integer_square_root(value):
    low = 0
    high = value
    while low <= high:
        middle = (low + high) // 2
        square = middle * middle
        if square == value:
            return middle
        if square < value:
            low = middle + 1
        else:
            high = middle - 1
    raise ValueError("grid is not square")


def reconstruct_grid(adjacency):
    corner_lights = [
        light for light, neighbors in adjacency.items()
        if len(neighbors) == 2
    ]
    if len(corner_lights) != 4:
        raise ValueError("expected four corner lights")

    side = integer_square_root(len(adjacency)) - 1
    origin = corner_lights[0]
    origin_distance = distances(adjacency, origin)
    adjacent_corners = [
        light for light in corner_lights
        if light != origin and origin_distance[light] == side
    ]
    if len(adjacent_corners) != 2:
        raise ValueError("could not identify adjacent corners")

    x_corner = adjacent_corners[0]
    y_corner = adjacent_corners[1]
    x_distance = distances(adjacency, x_corner)
    y_distance = distances(adjacency, y_corner)

    coordinates = {}
    for light in adjacency:
        x = (origin_distance[light] - x_distance[light] + side) // 2
        y = (origin_distance[light] - y_distance[light] + side) // 2
        coordinates[light] = (x, y)

    return coordinates


def orient_grid(adjacency, anchors, light):
    abstract = reconstruct_grid(adjacency)

    first = abstract[1]
    second = abstract[2]
    third = abstract[3]

    ax = second[0] - first[0]
    ay = second[1] - first[1]
    bx = third[0] - first[0]
    by = third[1] - first[1]
    determinant = ax * by - ay * bx
    if determinant == 0:
        raise ValueError("anchor lights are collinear in the reconstructed grid")

    wx2, wy2 = anchors[2][0] - anchors[1][0], anchors[2][1] - anchors[1][1]
    wx3, wy3 = anchors[3][0] - anchors[1][0], anchors[3][1] - anchors[1][1]

    m11 = Fraction(wx2 * by - wx3 * ay, determinant)
    m12 = Fraction(wx3 * ax - wx2 * bx, determinant)
    m21 = Fraction(wy2 * by - wy3 * ay, determinant)
    m22 = Fraction(wy3 * ax - wy2 * bx, determinant)

    x, y = abstract[light]
    dx = x - first[0]
    dy = y - first[1]
    target_x = Fraction(anchors[1][0]) + m11 * dx + m12 * dy
    target_y = Fraction(anchors[1][1]) + m21 * dx + m22 * dy

    if target_x.denominator != 1 or target_y.denominator != 1:
        raise ValueError("target coordinates are not integers")

    return target_x.numerator, target_y.numerator


def solve_part_one(text):
    return find_middle_light(parse_manual(text))


def solve_part_two(text):
    adjacency = parse_manual(text)
    anchors = {
        1: (47, 30),
        2: (29, 59),
        3: (56, 35),
    }
    return orient_grid(adjacency, anchors, 2026)


if __name__ == "__main__":
    example = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3"""
    example_adjacency = parse_manual(example)
    assert find_middle_light(example_adjacency) == 6

    example_anchors = {
        1: (11, 20),
        2: (10, 22),
        3: (12, 20),
    }
    assert orient_grid(example_adjacency, example_anchors, 7) == (12, 22)

    repository_root = Path(__file__).resolve().parents[3]
    puzzle_input = repository_root / "inputs" / "day06" / "puzzle_input.txt"
    text = puzzle_input.read_text()

    print("Part One:", solve_part_one(text))
    print("Part Two:", solve_part_two(text))
