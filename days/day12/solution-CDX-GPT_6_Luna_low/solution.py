from collections import deque
from heapq import heappop, heappush
from pathlib import Path
import re


INPUT = Path(__file__).resolve().parents[3] / "inputs/day12/puzzle_input.txt"
SIDES = ("N", "E", "S", "W")


def parse_rooms(text):
    rooms = {}
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        match = re.fullmatch(r'Room "([^"]+)":', lines[i])
        if not match:
            i += 1
            continue
        name = match.group(1)
        recursive = tuple(lines[i + 2 : i + 21])
        mundane = tuple(lines[i + 22 : i + 41])
        if len(recursive) != 19 or len(mundane) != 19:
            raise ValueError(f"Incomplete room definition: {name}")
        rooms[name] = recursive, mundane
        i += 42
    return rooms


def boundary_cells(grid):
    n = len(grid)
    middle = n // 2
    return ((0, middle), (middle, n - 1), (n - 1, middle), (middle, 0))


def mundane_distances(grid):
    """Shortest distances among this room's four doorway cells."""
    n = len(grid)
    portals = boundary_cells(grid)
    result = []
    for start in portals:
        if grid[start[0]][start[1]] != ".":
            raise ValueError(f"Missing doorway at {start}")
        distances = {start: 0}
        queue = deque([start])
        while queue:
            r, c = queue.popleft()
            for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                if (
                    0 <= nr < n
                    and 0 <= nc < n
                    and grid[nr][nc] == "."
                    and (nr, nc) not in distances
                ):
                    distances[nr, nc] = distances[r, c] + 1
                    queue.append((nr, nc))
        result.append(tuple(distances.get(portal, 10**30) for portal in portals))
    return tuple(result)


def expand_distances(recursive_grid, previous):
    """Compose the 19x19 child rooms as a weighted doorway graph."""
    n = len(recursive_grid)
    count = n * n * 4
    graph = [[] for _ in range(count)]

    def node(r, c, side):
        return (r * n + c) * 4 + side

    # Movement within each child room, represented by its doorway distances.
    for r, row in enumerate(recursive_grid):
        for c, kind in enumerate(row):
            matrix = previous[kind]
            base = (r * n + c) * 4
            for a in range(4):
                for b in range(4):
                    if a != b and matrix[a][b] < 10**30:
                        graph[base + a].append((base + b, matrix[a][b]))

    # A doorway joins the matching doorway of the adjacent child room in one step.
    for r in range(n):
        for c in range(n):
            if c + 1 < n:
                a, b = node(r, c, 1), node(r, c + 1, 3)
                graph[a].append((b, 1))
                graph[b].append((a, 1))
            if r + 1 < n:
                a, b = node(r, c, 2), node(r + 1, c, 0)
                graph[a].append((b, 1))
                graph[b].append((a, 1))

    mid = n // 2
    outer = (
        node(0, mid, 0),
        node(mid, n - 1, 1),
        node(n - 1, mid, 2),
        node(mid, 0, 3),
    )
    matrices = []
    for start in outer:
        distances = [10**30] * count
        distances[start] = 0
        heap = [(0, start)]
        while heap:
            distance, here = heappop(heap)
            if distance != distances[here]:
                continue
            for there, cost in graph[here]:
                candidate = distance + cost
                if candidate < distances[there]:
                    distances[there] = candidate
                    heappush(heap, (candidate, there))
        matrices.append(tuple(distances[target] for target in outer))
    return tuple(matrices)


def solve(rooms, root):
    distances = {name: mundane_distances(mundane) for name, (_, mundane) in rooms.items()}
    # The initial recursive map itself is one room-grid above the mundane leaves.
    # Eight further recursive expansions therefore require nine compositions.
    for level in range(1, 10):
        distances = {
            name: expand_distances(recursive, distances)
            for name, (recursive, _) in rooms.items()
        }
    # North and south doors are not relevant as endpoints, but can be used en route.
    return distances[root][3][1]


def main():
    rooms = parse_rooms(INPUT.read_text())
    print(solve(rooms, "T"))


if __name__ == "__main__":
    main()
