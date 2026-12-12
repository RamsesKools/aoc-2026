from collections import deque
from collections.abc import Iterable
from heapq import heappop, heappush
from pathlib import Path
import re

NORTH, EAST, SOUTH, WEST = range(4)
DIRECTIONS = ((-1, 0), (0, 1), (1, 0), (0, -1))
INPUT_PATH = Path(__file__).resolve().parents[3] / 'inputs' / 'day12' / 'puzzle_input.txt'

type Grid = tuple[str, ...]
type Port = tuple[int, int]  # (side, offset from the top or left)
type Summary = dict[Port, dict[Port, int]]


def parse(text: str) -> dict[str, tuple[Grid, Grid]]:
    rooms = {}
    for name, template, floor in re.findall(
        r'^Room "(.)":\s*\n\n([A-Za-z0-9]+(?:\n[A-Za-z0-9]+)*)\n\n([.#]+(?:\n[.#]+)*)',
        text,
        re.MULTILINE,
    ):
        rooms[name] = tuple(template.splitlines()), tuple(floor.splitlines())
    return rooms


def summarize_mundane(grid: Grid) -> Summary:
    size = len(grid)
    boundary = ((0, i) for i in range(size)), ((i, size - 1) for i in range(size)), (
        (size - 1, i) for i in range(size)
    ), ((i, 0) for i in range(size))
    ports = {
        (side, offset): (r, c)
        for side, cells in enumerate(boundary)
        for offset, (r, c) in enumerate(cells)
        if grid[r][c] == '.'
    }
    summary = {}
    for port, start in ports.items():
        distances = {start: 0}
        queue = deque([start])
        while queue:
            r, c = queue.popleft()
            for dr, dc in DIRECTIONS:
                nr, nc = nxt = r + dr, c + dc
                if 0 <= nr < size and 0 <= nc < size and grid[nr][nc] == '.' and nxt not in distances:
                    distances[nxt] = distances[r, c] + 1
                    queue.append(nxt)
        links = {p: distances[cell] for p, cell in ports.items() if p != port and cell in distances}
        if links:
            summary[port] = links
    return summary


def compose(template: Grid, children: dict[str, Summary], child_size: int) -> Summary:
    """Replace each child by its exact boundary-to-boundary distances."""
    n = len(template)
    edges: list[list[tuple[int, int]]] = []
    vertices: dict[tuple[int, int, Port], int] = {}
    exterior: dict[int, Port] = {}
    for r, row in enumerate(template):
        for c, name in enumerate(row):
            for port in children[name]:
                side, offset = port
                dr, dc = DIRECTIONS[side]
                nr, nc = r + dr, c + dc
                outside = not (0 <= nr < n and 0 <= nc < n)
                opposite = ((side + 2) % 4, offset)
                if not outside and opposite not in children[template[nr][nc]]:
                    continue
                vertex = vertices[r, c, port] = len(edges)
                edges.append([])
                if outside:
                    tile_offset = c if side in (NORTH, SOUTH) else r
                    exterior[vertex] = (side, tile_offset * child_size + offset)
                elif (neighbor := vertices.get((nr, nc, opposite))) is not None:
                    edges[vertex].append((neighbor, 1))
                    edges[neighbor].append((vertex, 1))

    for (r, c, port), vertex in vertices.items():
        for destination, distance in children[template[r][c]][port].items():
            if (neighbor := vertices.get((r, c, destination))) is not None:
                edges[vertex].append((neighbor, distance))

    # A component touching at most one exterior port cannot serve as a
    # through route, so it need not appear in the next level's graph.
    summary = {}
    seen = set()
    for start in exterior:
        if start in seen:
            continue
        component = [start]
        seen.add(start)
        terminals = []
        for vertex in component:
            if vertex in exterior:
                terminals.append(vertex)
            for neighbor, _ in edges[vertex]:
                if neighbor not in seen:
                    seen.add(neighbor)
                    component.append(neighbor)
        for i, start in enumerate(terminals[:-1]):
            targets = set(terminals[i + 1:])
            for end, distance in shortest_paths(edges, start, targets):
                a, b = exterior[start], exterior[end]
                summary.setdefault(a, {})[b] = distance
                summary.setdefault(b, {})[a] = distance
    return summary


def shortest_paths(
    edges: list[list[tuple[int, int]]], start: int, targets: set[int]
) -> Iterable[tuple[int, int]]:
    distances = {start: 0}
    queue = [(0, start)]
    while queue and targets:
        distance, vertex = heappop(queue)
        if distance != distances[vertex]:
            continue
        if vertex in targets:
            targets.remove(vertex)
            yield vertex, distance
        for neighbor, length in edges[vertex]:
            candidate = distance + length
            if neighbor not in distances or candidate < distances[neighbor]:
                distances[neighbor] = candidate
                heappush(queue, (candidate, neighbor))


def solve(text: str, expansions: int = 8) -> int:
    rooms = parse(text)
    summaries = {name: summarize_mundane(floor) for name, (_, floor) in rooms.items()}
    size = len(rooms['T'][1])
    for _ in range(expansions):
        summaries = {name: compose(template, summaries, size) for name, (template, _) in rooms.items()}
        size *= len(rooms['T'][0])
    # The initial recursive deployment is itself one composition.
    root = compose(rooms['T'][0], summaries, size)
    return min(
        distance
        for (side, _), links in root.items() if side == WEST
        for (other_side, _), distance in links.items() if other_side == EAST
    )


if __name__ == '__main__':
    print(solve(INPUT_PATH.read_text()))
