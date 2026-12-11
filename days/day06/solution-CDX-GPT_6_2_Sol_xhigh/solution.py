import sys
from collections import deque
from itertools import product
from math import isqrt
from pathlib import Path


Point = tuple[int, int]
PART_TWO_ANCHORS = {1: (47, 30), 2: (29, 59), 3: (56, 35)}


def parse_wires(text: str) -> dict[int, set[int]]:
    wires: dict[int, set[int]] = {}
    for line in text.splitlines():
        source, neighbors = line.split("-")
        light = int(source)
        connected = wires.setdefault(light, set())
        if neighbors:
            for neighbor in map(int, neighbors.split(",")):
                connected.add(neighbor)
                wires.setdefault(neighbor, set()).add(light)
    return wires


def distances(wires: dict[int, set[int]], start: int) -> dict[int, int]:
    distance = {start: 0}
    queue = deque([start])
    while queue:
        light = queue.popleft()
        for neighbor in wires[light]:
            if neighbor not in distance:
                distance[neighbor] = distance[light] + 1
                queue.append(neighbor)
    return distance


def grid_positions(wires: dict[int, set[int]]) -> dict[int, Point]:
    span = isqrt(len(wires)) - 1
    if span == 0:
        return {next(iter(wires)): (0, 0)}

    # Place two adjacent corners at (0, 0) and (span, 0).
    corner = next(light for light, neighbors in wires.items() if len(neighbors) == 2)
    first = distances(wires, corner)
    adjacent = next(
        light
        for light, neighbors in wires.items()
        if len(neighbors) == 2 and first[light] == span
    )
    second = distances(wires, adjacent)

    positions = {}
    for light, distance in first.items():
        # The two shortest paths have lengths x + y and span - x + y.
        x = (span + distance - second[light]) // 2
        positions[light] = (x, distance - x)
    return positions


def part_one(positions: dict[int, Point]) -> int:
    middle = isqrt(len(positions)) // 2
    return next(light for light, point in positions.items() if point == (middle, middle))


def part_two(
    positions: dict[int, Point], anchors: dict[int, Point], target: int
) -> Point:
    reference = next(iter(anchors))
    origin = positions[reference]
    known_x, known_y = anchors[reference]

    # Swap axes and choose their signs to try all eight orientations.
    for x_axis, y_axis in ((0, 1), (1, 0)):
        for sx, sy in product((1, -1), repeat=2):
            tx = known_x - sx * origin[x_axis]
            ty = known_y - sy * origin[y_axis]
            if all(
                (sx * positions[light][x_axis] + tx, sy * positions[light][y_axis] + ty)
                == point
                for light, point in anchors.items()
            ):
                position = positions[target]
                return sx * position[x_axis] + tx, sy * position[y_axis] + ty

    raise ValueError("No grid orientation matches the anchor coordinates")


if __name__ == "__main__":
    default_input = Path(__file__).resolve().parents[3] / "inputs/day06/puzzle_input.txt"
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else default_input
    positions = grid_positions(parse_wires(input_path.read_text()))
    print(part_one(positions))
    x, y = part_two(positions, PART_TWO_ANCHORS, 2026)
    print(f"{x},{y}")
