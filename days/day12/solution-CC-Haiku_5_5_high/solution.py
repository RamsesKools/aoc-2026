"""Advent of Code 2026, day 12, part 1: Unfathomable Workshop.

The workshop after eight recursive expansions is 19^10 cells on a side, so it
is never built. Instead, each block is summarised by the shortest distances
between its middle ports, and bigger blocks are composed from smaller ones:

- A mundane room has one opening per wall, in the middle (index n // 2), so a
  room is a tiny graph over its four middle ports.
- A block of a room type (its recursive grid, expanded k times) is summarised by
  C[s][t]: shortest distance between the middle ports of sides s and t,
  L[t]:     shortest distance from any port on the west side to middle port t,
  R[t]:     shortest distance from any port on the east side to middle port t.
- A block is composed from its n x n child blocks as a graph whose nodes are the
  middle ports of the children, joined by internal child distances and by
  unit-length steps across shared walls. Dijkstra on that graph gives C, L and R.
- The answer is a multi-source Dijkstra from the west-side children, ending at
  the east-side children.

The shortest path is assumed to cross block boundaries only at middle ports.
This is not proven here. It was checked against a brute-force search of the
fully expanded map: the real input with 0, 1 and 2 expansions, and the example
with 0 to 3 expansions. For the example with 8 expansions it gives 19472200, the
value the puzzle states.

Run with:  uv run python days/day12/solution-CC-Haiku_5_5_high/solution.py
Check the example first with:  ... solution.py --check
"""

from __future__ import annotations

import heapq
import re
import sys
from collections import deque
from pathlib import Path

INF = float("inf")
NORTH, EAST, SOUTH, WEST = range(4)
PART1_EXPANSIONS = 8
ROOM_HEADER = re.compile(r'Room "(.)":')

HERE = Path(__file__).resolve()
REPO = HERE.parents[3]
INPUT_PATH = REPO / "inputs" / "day12" / "puzzle_input.txt"
EXAMPLE_PATH = HERE.parents[1] / "part1.md"


def parse_rooms(text: str) -> dict[str, tuple[list[str], list[str]]]:
    """Return {name: (recursive grid rows, mundane shape rows)}."""
    lines = [line.strip() for line in text.splitlines()]
    rooms: dict[str, tuple[list[str], list[str]]] = {}
    i = 0
    while i < len(lines):
        header = ROOM_HEADER.fullmatch(lines[i])
        if header is None:
            i += 1
            continue
        name = header.group(1)
        i += 1
        while i < len(lines) and not lines[i]:
            i += 1
        recursive: list[str] = []
        while i < len(lines) and lines[i]:
            recursive.append(lines[i])
            i += 1
        n = len(recursive)
        while i < len(lines) and not lines[i]:
            i += 1
        mundane = lines[i : i + n]
        i += n
        rooms[name] = (recursive, mundane)
    return rooms


def mundane_block(shape: list[str], n: int) -> tuple[list[list[float]], list[float], list[float]]:
    """Distances between the middle ports of a mundane room (C, L, R)."""
    m = n // 2
    walls = {
        NORTH: [shape[0][k] for k in range(n)],
        EAST: [shape[k][n - 1] for k in range(n)],
        SOUTH: [shape[n - 1][k] for k in range(n)],
        WEST: [shape[k][0] for k in range(n)],
    }
    for side, cells in walls.items():
        openings = [k for k, ch in enumerate(cells) if ch == "."]
        if openings != [m]:
            raise ValueError(f"expected one middle opening per wall, found {openings} on side {side}")

    ports = center_ports(n)
    C = [[INF] * 4 for _ in range(4)]
    for a in range(4):
        start = ports[a]
        dist = {start: 0}
        queue = deque([start])
        while queue:
            r, c = queue.popleft()
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n and shape[nr][nc] == "." and (nr, nc) not in dist:
                    dist[(nr, nc)] = dist[(r, c)] + 1
                    queue.append((nr, nc))
        for b in range(4):
            C[a][b] = dist.get(ports[b], INF)
    L = [C[WEST][t] for t in range(4)]
    R = [C[EAST][t] for t in range(4)]
    return C, L, R


def center_ports(n: int) -> list[tuple[int, int]]:
    m = n // 2
    return [(0, m), (m, n - 1), (n - 1, m), (m, 0)]  # north, east, south, west


def node_id(n: int, r: int, c: int, side: int) -> int:
    return (r * n + c) * 4 + side


def dijkstra(grid: list[list[str]], n: int, data: dict, sources: list[tuple[int, float]]) -> list[float]:
    """Shortest distances over the children graph of one block.

    Nodes are (child row, child column, side). A child's sides are joined by its
    internal distances C; neighbouring children are joined by unit steps.
    """
    dist = [INF] * (n * n * 4)
    heap: list[tuple[float, int]] = []
    for node, d0 in sources:
        if d0 < dist[node]:
            dist[node] = d0
            heapq.heappush(heap, (d0, node))
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue
        cell, side = divmod(u, 4)
        r, c = divmod(cell, n)
        C = data[grid[r][c]][0]
        neighbours: list[tuple[int, float]] = []
        for t in range(4):
            if t != side and C[side][t] < INF:
                neighbours.append((cell * 4 + t, C[side][t]))
        if side == EAST and c + 1 < n:
            neighbours.append((node_id(n, r, c + 1, WEST), 1))
        if side == WEST and c > 0:
            neighbours.append((node_id(n, r, c - 1, EAST), 1))
        if side == NORTH and r > 0:
            neighbours.append((node_id(n, r - 1, c, SOUTH), 1))
        if side == SOUTH and r + 1 < n:
            neighbours.append((node_id(n, r + 1, c, NORTH), 1))
        for v, w in neighbours:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                heapq.heappush(heap, (nd, v))
    return dist


def compose(grid: list[list[str]], n: int, data: dict) -> tuple[list[list[float]], list[float], list[float]]:
    """Summarise a block whose n x n children have summaries in data."""
    m = n // 2
    centers = [
        node_id(n, 0, m, NORTH),
        node_id(n, m, n - 1, EAST),
        node_id(n, n - 1, m, SOUTH),
        node_id(n, m, 0, WEST),
    ]
    from_center = [dijkstra(grid, n, data, [(u, 0)]) for u in centers]
    C = [[from_center[s][centers[t]] for t in range(4)] for s in range(4)]
    L = [
        min(data[grid[r][0]][1][t0] + from_center[t][node_id(n, r, 0, t0)] for r in range(n) for t0 in range(4))
        for t in range(4)
    ]
    R = [
        min(data[grid[r][n - 1]][2][t0] + from_center[t][node_id(n, r, n - 1, t0)] for r in range(n) for t0 in range(4))
        for t in range(4)
    ]
    return C, L, R


def shortest_steps(rooms: dict[str, tuple[list[str], list[str]]], top: str, expansions: int) -> float:
    sizes = {len(recursive) for recursive, _ in rooms.values()}
    if len(sizes) != 1:
        raise ValueError(f"rooms have different sizes: {sizes}")
    (n,) = sizes
    grids = {
        name: [[recursive[r][c] for c in range(n)] for r in range(n)]
        for name, (recursive, _) in rooms.items()
    }
    data = {name: mundane_block(mundane, n) for name, (_, mundane) in rooms.items()}
    for _ in range(expansions):
        data = {name: compose(grids[name], n, data) for name in rooms}

    top_grid = grids[top]
    sources = [
        (node_id(n, r, 0, t0), data[top_grid[r][0]][1][t0]) for r in range(n) for t0 in range(4)
    ]
    dist = dijkstra(top_grid, n, data, sources)
    return min(
        dist[node_id(n, r, n - 1, t1)] + data[top_grid[r][n - 1]][2][t1]
        for r in range(n)
        for t1 in range(4)
    )


def check_example() -> None:
    rooms = parse_rooms(EXAMPLE_PATH.read_text())
    assert shortest_steps(rooms, "T", 0) == 40
    answer = shortest_steps(rooms, "T", 8)
    assert answer == 19472200, answer
    print("example checks passed (0 expansions: 40, 8 expansions: 19472200)")


def main() -> None:
    if "--check" in sys.argv:
        check_example()
        return
    rooms = parse_rooms(INPUT_PATH.read_text())
    print(int(shortest_steps(rooms, "T", PART1_EXPANSIONS)))


if __name__ == "__main__":
    main()
