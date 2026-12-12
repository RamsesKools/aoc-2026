import re
from heapq import heappop, heappush
from pathlib import Path

type Point = tuple[int, int]
type Edge = tuple[Point, Point, int]
type Graph = dict[Point, list[tuple[Point, int]]]
type Grid = tuple[str, ...]

HEADER = re.compile(r'^Room "(.)":$', re.MULTILINE)
INPUT = Path(__file__).resolve().parents[3] / "inputs/day12/puzzle_input.txt"


def parse(text: str) -> tuple[dict[str, Grid], dict[str, Grid]]:
    _, *blocks = HEADER.split(text.strip())
    recursive, mundane = {}, {}
    for name, block in zip(blocks[::2], blocks[1::2], strict=True):
        layout, maze = block.strip().split("\n\n")
        recursive[name] = tuple(layout.splitlines())
        mundane[name] = tuple(maze.splitlines())
    return recursive, mundane


def add_edge(graph: Graph, a: Point, b: Point, cost: int) -> None:
    graph.setdefault(a, []).append((b, cost))
    graph.setdefault(b, []).append((a, cost))


def boundary_distances(graph: Graph, size: int) -> list[Edge]:
    """Keep one weighted edge per reachable pair of boundary cells."""
    boundary = [p for p in graph if 0 in p or size - 1 in p]
    order = {p: i for i, p in enumerate(boundary)}
    edges = []
    for i, start in enumerate(boundary):
        distances = {start: 0}
        queue = [(0, start)]
        while queue:
            distance, point = heappop(queue)
            if distance != distances[point]:
                continue
            if order.get(point, -1) > i:
                edges.append((start, point, distance))
            for neighbor, cost in graph[point]:
                candidate = distance + cost
                previous = distances.get(neighbor)
                if previous is None or candidate < previous:
                    distances[neighbor] = candidate
                    heappush(queue, (candidate, neighbor))
    return edges


def mundane_distances(maze: Grid) -> list[Edge]:
    size = len(maze)
    # Closed corners mean every boundary cell has at most one step out of
    # its block. A cell that can't reach another boundary cell is then useless.
    if any(maze[y][x] != "#" for y in (0, size - 1) for x in (0, size - 1)):
        raise ValueError("Expected closed room corners")

    graph: Graph = {}
    for y, row in enumerate(maze):
        for x, cell in enumerate(row):
            if cell == ".":
                if x + 1 < size and row[x + 1] == ".":
                    add_edge(graph, (y, x), (y, x + 1), 1)
                if y + 1 < size and maze[y + 1][x] == ".":
                    add_edge(graph, (y, x), (y + 1, x), 1)
    return boundary_distances(graph, size)


def compose(layout: Grid, child_size: int, children: dict[str, list[Edge]]) -> list[Edge]:
    graph: Graph = {}
    size = len(layout) * child_size
    for row, line in enumerate(layout):
        for col, name in enumerate(line):
            y, x = row * child_size, col * child_size
            for (ay, ax), (by, bx), cost in children[name]:
                add_edge(graph, (y + ay, x + ax), (y + by, x + bx), cost)

    # Add one step across each seam where both boundary cells are usable.
    for y, x in graph:
        if x % child_size == child_size - 1 and (y, x + 1) in graph:
            add_edge(graph, (y, x), (y, x + 1), 1)
        if y % child_size == child_size - 1 and (y + 1, x) in graph:
            add_edge(graph, (y, x), (y + 1, x), 1)

    return boundary_distances(graph, size)


def solve(text: str, expansions: int = 8) -> int:
    recursive, mundane = parse(text)
    size = len(mundane["T"])
    summaries = {name: mundane_distances(maze) for name, maze in mundane.items()}
    # The first composition is the initial recursive T; expansions add
    # another layer each. Every copy of a room at a given depth shares a summary.
    for _ in range(expansions + 1):
        summaries = {
            name: compose(layout, size, summaries) for name, layout in recursive.items()
        }
        size *= len(recursive["T"])

    return min(
        distance
        for (_, ax), (_, bx), distance in summaries["T"]
        if {ax, bx} == {0, size - 1}
    )


if __name__ == "__main__":
    print(solve(INPUT.read_text()))
