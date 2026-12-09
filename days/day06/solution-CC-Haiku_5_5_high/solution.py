"""Advent of Code 2026, day 6, part 1: the light in the middle of the grid.

The instruction manual lists the wires of a square grid of lights. Each wire
joins two orthogonally adjacent lights. To find the centre light, rebuild the
grid layout from the wiring and read off the light at the middle cell.

Approach:
1. Parse the wiring into an undirected graph and check that it has the shape
   of an n x n grid (N = n*n lights, 2n(n-1) wires).
2. Pick a corner light (degree 2) as the origin. In a grid graph, the graph
   distance between two lights equals the Manhattan distance between their
   cells. So a second corner one side away from the origin gives both
   coordinates: with d0 = distance to the origin and d1 = distance to that
   corner, col = (d0 - d1 + n - 1) / 2 and row = d0 - col.
3. Check that the layout is a bijection onto the n x n grid and that every
   wire joins two adjacent cells. If that holds, the graph really is that grid.
4. The middle cell of an odd-sized grid is ((n-1)/2, (n-1)/2).
"""

from __future__ import annotations

import math
import sys
from collections import deque
from pathlib import Path

INPUT_PATH = Path(__file__).resolve().parents[3] / "inputs" / "day06" / "puzzle_input.txt"

EXAMPLE = """\
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""


def parse(text: str) -> dict[int, set[int]]:
    graph: dict[int, set[int]] = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        head, _, tail = line.partition("-")
        if not tail:
            raise ValueError(f"malformed line: {raw!r}")
        a = int(head)
        graph.setdefault(a, set())
        for b_text in tail.split(","):
            b = int(b_text)
            graph.setdefault(b, set())
            if a == b:
                raise ValueError(f"light {a} wired to itself")
            graph[a].add(b)
            graph[b].add(a)
    return graph


def bfs(graph: dict[int, set[int]], start: int) -> dict[int, int]:
    dist = {start: 0}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for nxt in graph[node]:
            if nxt not in dist:
                dist[nxt] = dist[node] + 1
                queue.append(nxt)
    if len(dist) != len(graph):
        raise ValueError("wiring is not connected")
    return dist


def layout(graph: dict[int, set[int]]) -> dict[tuple[int, int], int]:
    """Return a map (row, col) -> light ID for an n x n grid graph."""
    total = len(graph)
    n = math.isqrt(total)
    if n * n != total:
        raise ValueError(f"{total} lights is not a square number")
    if n < 2:
        raise ValueError("grid too small")
    expected_edges = 2 * n * (n - 1)
    actual_edges = sum(len(nbrs) for nbrs in graph.values()) // 2
    if actual_edges != expected_edges:
        raise ValueError(f"expected {expected_edges} wires for {n}x{n}, found {actual_edges}")

    corners = [node for node, nbrs in graph.items() if len(nbrs) == 2]
    if len(corners) != 4:
        raise ValueError(f"expected 4 corner lights (degree 2), found {len(corners)}")

    origin = corners[0]
    d0 = bfs(graph, origin)
    # The two corners along the same side as the origin are both n-1 away.
    # Either one gives a valid (possibly mirrored) orientation.
    side = next((c for c in corners if c != origin and d0[c] == n - 1), None)
    if side is None:
        raise ValueError("no corner is n-1 steps from the origin corner")
    d1 = bfs(graph, side)

    cells: dict[int, tuple[int, int]] = {}
    for node in graph:
        twice_col = d0[node] - d1[node] + (n - 1)
        if twice_col % 2:
            raise ValueError("distances do not fit a grid")
        col = twice_col // 2
        row = d0[node] - col
        if not (0 <= row < n and 0 <= col < n):
            raise ValueError(f"light {node} falls outside the grid")
        cells[node] = (row, col)

    grid = {cell: node for node, cell in cells.items()}
    if len(grid) != total:
        raise ValueError("two lights map to the same cell")

    for node, nbrs in graph.items():
        r, c = cells[node]
        for nxt in nbrs:
            nr, nc = cells[nxt]
            if abs(r - nr) + abs(c - nc) != 1:
                raise ValueError(f"wire {node}-{nxt} does not join adjacent cells")

    return grid


def middle_light(text: str) -> int:
    graph = parse(text)
    grid = layout(graph)
    n = math.isqrt(len(graph))
    if n % 2 == 0:
        raise ValueError(f"{n}x{n} grid has no exact middle cell")
    mid = (n - 1) // 2
    return grid[(mid, mid)]


def orientations():
    """The 8 flips and rotations of the plane, as functions (row, col) -> (x, y)."""
    for swap in (False, True):
        for sx in (1, -1):
            for sy in (1, -1):
                def transform(r: int, c: int, swap=swap, sx=sx, sy=sy) -> tuple[int, int]:
                    a, b = (c, r) if swap else (r, c)
                    return sx * a, sy * b
                yield transform


def locate(text: str, targets: dict[int, tuple[int, int]], light: int) -> tuple[int, int]:
    """Orient the grid so that each target light sits at its given (x, y), then return
    the (x, y) of `light`."""
    graph = parse(text)
    grid = layout(graph)
    cell_of = {node: cell for cell, node in grid.items()}
    anchor = min(targets)

    matches = []
    for transform in orientations():
        ax, ay = transform(*cell_of[anchor])
        tx, ty = targets[anchor]
        dx, dy = tx - ax, ty - ay  # translation that puts the anchor on its target
        if all(
            (lambda p: (p[0] + dx, p[1] + dy))(transform(*cell_of[i])) == targets[i]
            for i in targets
        ):
            matches.append((transform, dx, dy))

    if len(matches) != 1:
        raise ValueError(f"expected exactly one orientation, found {len(matches)}")
    transform, dx, dy = matches[0]
    px, py = transform(*cell_of[light])
    return px + dx, py + dy


def main() -> int:
    example_answer = middle_light(EXAMPLE)
    if example_answer != 6:
        print(f"example failed: got {example_answer}, expected 6", file=sys.stderr)
        return 1
    print("example ok (6)")

    text = INPUT_PATH.read_text()
    print(middle_light(text))

    example_targets = {1: (11, 20), 2: (10, 22), 3: (12, 20)}
    example_light7 = locate(EXAMPLE, example_targets, 7)
    if example_light7 != (12, 22):
        print(f"part 2 example failed: got {example_light7}, expected (12, 22)", file=sys.stderr)
        return 1
    print("part 2 example ok (12,22)")

    targets = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
    x, y = locate(text, targets, 2026)
    print(f"{x},{y}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
