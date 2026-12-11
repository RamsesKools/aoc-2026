from collections import defaultdict, deque
from pathlib import Path


def parse(text):
    graph = defaultdict(set)
    for line in text.splitlines():
        light, neighbors = line.split("-")
        light = int(light)
        for neighbor in map(int, neighbors.split(",")):
            graph[light].add(neighbor)
            graph[neighbor].add(light)
    return graph


def distances(graph, start):
    distance = {start: 0}
    queue = deque([start])
    while queue:
        light = queue.popleft()
        for neighbor in graph[light]:
            if neighbor not in distance:
                distance[neighbor] = distance[light] + 1
                queue.append(neighbor)
    return distance


def part1(graph):
    # The largest distance to a corner is the sum of the larger
    # offsets to the edges on each axis, uniquely minimized at the center.
    corners = [distances(graph, light) for light in graph if len(graph[light]) == 2]
    return min(graph, key=lambda light: max(d[light] for d in corners))


def part2(graph, anchors, target):
    corners = [light for light in graph if len(graph[light]) == 2]
    origin = corners[0]
    d0 = distances(graph, origin)
    adjacent = min(corners[1:], key=d0.__getitem__)
    span = d0[adjacent]
    d1 = distances(graph, adjacent)

    def position(light):
        # Distances from (0, 0) and (span, 0) are x+y and span-x+y.
        x = (span + d0[light] - d1[light]) // 2
        return x, d0[light] - x

    positions = {light: position(light) for light in (*anchors, target)}
    matches = []
    for swap in (False, True):
        for sx in (-1, 1):
            for sy in (-1, 1):
                oriented = {
                    light: (sx * y, sy * x) if swap else (sx * x, sy * y)
                    for light, (x, y) in positions.items()
                }
                ax, ay = anchors[1]
                ox, oy = oriented[1]
                dx, dy = ax - ox, ay - oy
                placed = {light: (x + dx, y + dy) for light, (x, y) in oriented.items()}
                if all(placed[light] == point for light, point in anchors.items()):
                    matches.append(placed[target])
    result, = matches
    return result


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[3]
    graph = parse((root / "inputs/day06/puzzle_input.txt").read_text())
    print(part1(graph))
    x, y = part2(graph, {1: (47, 30), 2: (29, 59), 3: (56, 35)}, 2026)
    print(f"{x},{y}")
