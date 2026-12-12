#!/usr/bin/env python3
"""Hierarchical shortest paths through the recursively deployed rooms."""

from __future__ import annotations

import argparse
import heapq
import re
from collections import deque
from pathlib import Path

INF = 10**30
SIDES = ("U", "R", "D", "L")
DELTA = {"U": (-1, 0), "R": (0, 1), "D": (1, 0), "L": (0, -1)}
OPPOSITE = {"U": "D", "R": "L", "D": "U", "L": "R"}


def read_rooms(path: Path) -> dict[str, tuple[list[str], list[str]]]:
    """Read recursive and mundane diagrams from a puzzle/input text file."""
    lines = path.read_text().splitlines()
    rooms: dict[str, tuple[list[str], list[str]]] = {}
    i = 0
    while i < len(lines):
        match = re.fullmatch(r'Room "([^"]+)":', lines[i].strip())
        if not match:
            i += 1
            continue
        name = match.group(1)
        grids: list[list[str]] = []
        i += 1
        while i < len(lines) and len(grids) < 2:
            while i < len(lines) and (not lines[i].strip() or lines[i].strip().startswith("```")):
                i += 1
            if i >= len(lines):
                break
            grid: list[str] = []
            while i < len(lines) and lines[i].strip() and not lines[i].strip().startswith("```"):
                grid.append(lines[i].strip())
                i += 1
            if grid:
                grids.append(grid)
        if len(grids) == 2:
            rooms[name] = (grids[0], grids[1])
    if not rooms:
        raise ValueError(f"No room diagrams found in {path}")
    return rooms


def get_side_cells(floor: list[str]) -> dict[str, tuple[int, int]]:
    height, width = len(floor), len(floor[0])
    if height != width or any(len(row) != width for row in floor):
        raise ValueError("Room maps must be square")
    mid = height // 2
    return {
        "U": (0, mid),
        "R": (mid, width - 1),
        "D": (height - 1, mid),
        "L": (mid, 0),
    }


def mundane_distances(floor: list[str]) -> dict[str, dict[str, int]]:
    """Shortest distances among the four door cells of one mundane room."""
    n = len(floor)
    sides = get_side_cells(floor)
    result: dict[str, dict[str, int]] = {}
    for source_side, (sr, sc) in sides.items():
        distances = [[-1] * n for _ in range(n)]
        distances[sr][sc] = 0
        queue = deque([(sr, sc)])
        while queue:
            r, c = queue.popleft()
            for dr, dc in DELTA.values():
                nr, nc = r + dr, c + dc
                if (
                    0 <= nr < n
                    and 0 <= nc < n
                    and floor[nr][nc] == "."
                    and distances[nr][nc] < 0
                ):
                    distances[nr][nc] = distances[r][c] + 1
                    queue.append((nr, nc))
        result[source_side] = {
            target_side: (
                distances[tr][tc]
                if distances[tr][tc] >= 0
                else INF
            )
            for target_side, (tr, tc) in sides.items()
        }
    return result


def dijkstra(
    adjacency: list[list[tuple[int, int]]], sources: list[int]
) -> list[int]:
    distances = [INF] * len(adjacency)
    queue: list[tuple[int, int]] = []
    for source in sources:
        if distances[source] != 0:
            distances[source] = 0
            heapq.heappush(queue, (0, source))
    while queue:
        distance, node = heapq.heappop(queue)
        if distance != distances[node]:
            continue
        for neighbor, cost in adjacency[node]:
            candidate = distance + cost
            if candidate < distances[neighbor]:
                distances[neighbor] = candidate
                heapq.heappush(queue, (candidate, neighbor))
    return distances


def composed_graph(
    labels: list[str],
    child_distances: dict[str, dict[str, int]],
) -> tuple[list[list[tuple[int, int]]], dict[str, list[int]]]:
    """Build the 4-port graph for a template filled with child rooms."""
    n = len(labels)
    if any(len(row) != n for row in labels):
        raise ValueError("Recursive maps must be square")

    def node(r: int, c: int, side: str) -> int:
        return (r * n + c) * 4 + SIDES.index(side)

    adjacency: list[list[tuple[int, int]]] = [[] for _ in range(n * n * 4)]

    def add_edge(a: int, b: int, cost: int) -> None:
        if cost < INF:
            adjacency[a].append((b, cost))
            adjacency[b].append((a, cost))

    for r, row in enumerate(labels):
        for c, room in enumerate(row):
            matrix = child_distances[room]
            for entry in SIDES:
                for exit_side in SIDES:
                    if entry != exit_side:
                        add_edge(
                            node(r, c, entry),
                            node(r, c, exit_side),
                            matrix[entry][exit_side],
                        )
            if c + 1 < n:
                add_edge(node(r, c, "R"), node(r, c + 1, "L"), 1)
            if r + 1 < n:
                add_edge(node(r, c, "D"), node(r + 1, c, "U"), 1)

    mid = n // 2
    outside = {
        "U": [node(0, mid, "U")],
        "R": [node(mid, n - 1, "R")],
        "D": [node(n - 1, mid, "D")],
        "L": [node(mid, 0, "L")],
    }
    return adjacency, outside


def compose_distances(
    labels: list[str],
    child_distances: dict[str, dict[str, int]],
) -> dict[str, dict[str, int]]:
    adjacency, outside = composed_graph(labels, child_distances)
    result = {side: {} for side in SIDES}
    for source_side in SIDES:
        distances = dijkstra(adjacency, outside[source_side])
        for target_side in SIDES:
            result[source_side][target_side] = min(
                distances[node] for node in outside[target_side]
            )
    return result


def representative_expansion_answer(
    labels: list[str],
    child_distances: dict[str, dict[str, int]],
) -> int:
    """Shortest crossing using the represented outer door of each edge child."""
    adjacency, _ = composed_graph(labels, child_distances)
    n = len(labels)

    def node(r: int, c: int, side: str) -> int:
        return (r * n + c) * 4 + SIDES.index(side)

    sources = [node(r, 0, "L") for r in range(n)]
    targets = {node(r, n - 1, "R") for r in range(n)}
    distances = dijkstra(adjacency, sources)
    return min(distances[target] for target in targets)


def solve(path: Path, expansions: int) -> tuple[int, list[dict[str, dict[str, int]]]]:
    rooms = read_rooms(path)
    n = len(next(iter(rooms.values()))[0])
    for name, (recursive, floor) in rooms.items():
        if len(recursive) != n or len(floor) != n:
            raise ValueError(f"Room {name!r} has inconsistent dimensions")
        if any(len(row) != n for row in recursive + floor):
            raise ValueError(f"Room {name!r} has a non-square diagram")

    distances = {name: mundane_distances(floor) for name, (_, floor) in rooms.items()}
    root_recursive = rooms["T"][0]
    levels = [distances]
    # The initial recursive template is deployed into mundane rooms even when
    # the requested recursive-expansion count is zero.  The final graph below
    # accounts for that initial deployment plus the selected expansions.
    for _ in range(expansions):
        distances = {
            name: compose_distances(recursive, distances)
            for name, (recursive, _) in rooms.items()
        }
        levels.append(distances)

    answer = representative_expansion_answer(root_recursive, distances)
    return answer, levels


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("inputs/day12/puzzle_input.txt"),
    )
    parser.add_argument("--expansions", type=int, default=8)
    args = parser.parse_args()
    answer, _ = solve(args.input, args.expansions)
    print(answer)


if __name__ == "__main__":
    main()
