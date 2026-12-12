"""Find the shortest path with matching upper and lower bounds.

A mundane room has one door per side. A recursively expanded room has many,
so merely retaining its four midpoint doors would give only an upper bound.
For a lower bound, instead allow free travel between all doors on each side.
Both bounds compose using shortest paths through the grid of child rooms.
They happen to coincide for the supplied puzzle and example.
"""

from collections import deque
from heapq import heappop, heappush
from math import inf
from pathlib import Path
import re


def parse(text):
    pattern = r'Room "(.)":\s*\n([\w\n]+?)\n\s*\n([.#\n]+)'
    return {
        m.group(1): (m.group(2).strip().splitlines(), m.group(3).strip().splitlines())
        for m in re.finditer(pattern, text)
    }


# Sides are north, east, south, west.
DR = (-1, 0, 1, 0)
DC = (0, 1, 0, -1)


def mundane_distances(grid):
    n = len(grid)
    doors = [(0, n // 2), (n // 2, n - 1), (n - 1, n // 2), (n // 2, 0)]
    distances = []
    for start in doors:
        queue = deque([start])
        dist = {start: 0}
        while queue:
            r, c = queue.popleft()
            for dr, dc in zip(DR, DC):
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n and grid[nr][nc] == "." and (nr, nc) not in dist:
                    dist[nr, nc] = dist[r, c] + 1
                    queue.append((nr, nc))
        distances.append([dist.get(end, inf) for end in doors])
    return distances


def distances_in_grid(grid, matrices, starts):
    n = len(grid)
    dist = [inf] * (n * n * 4)
    queue = []
    for node in starts:
        dist[node] = 0
        heappush(queue, (0, node))
    while queue:
        cost, node = heappop(queue)
        if cost != dist[node]:
            continue
        cell, side = divmod(node, 4)
        r, c = divmod(cell, n)
        row = matrices[grid[r][c]][side]
        for new_side in range(4):
            neighbor = 4 * cell + new_side
            new_cost = cost + row[new_side]
            if new_cost < dist[neighbor]:
                dist[neighbor] = new_cost
                heappush(queue, (new_cost, neighbor))
        nr, nc = r + DR[side], c + DC[side]
        if 0 <= nr < n and 0 <= nc < n:
            neighbor = 4 * (nr * n + nc) + (side + 2) % 4
            if cost + 1 < dist[neighbor]:
                dist[neighbor] = cost + 1
                heappush(queue, (cost + 1, neighbor))
    return dist


def boundary_nodes(n):
    return [
        [4 * c for c in range(n)],
        [4 * (r * n + n - 1) + 1 for r in range(n)],
        [4 * ((n - 1) * n + c) + 2 for c in range(n)],
        [4 * (r * n) + 3 for r in range(n)],
    ]


def solve_bound(rooms, expansions, relaxed):
    """Compute a lower bound if relaxed, or a realizable upper bound otherwise."""
    matrices = {name: mundane_distances(grid) for name, (_, grid) in rooms.items()}
    for _ in range(expansions):
        new = {}
        for name, (grid, _) in rooms.items():
            n = len(grid)
            boundaries = boundary_nodes(n)
            if not relaxed:
                # A midpoint is a real door, as all room sizes here are odd.
                boundaries = [[side[n // 2]] for side in boundaries]
            new[name] = []
            for starts in boundaries:
                dist = distances_in_grid(grid, matrices, starts)
                new[name].append([min(dist[node] for node in ends) for ends in boundaries])
        matrices = new
    grid = rooms["T"][0]
    boundaries = boundary_nodes(len(grid))
    dist = distances_in_grid(grid, matrices, boundaries[3])
    return min(dist[node] for node in boundaries[1])


def solve(rooms, expansions=8):
    lower = solve_bound(rooms, expansions, relaxed=True)
    upper = solve_bound(rooms, expansions, relaxed=False)
    if lower != upper or lower == inf:
        raise ValueError(f"Bounds did not yield a finite exact answer: {lower}, {upper}")
    return upper


if __name__ == "__main__":
    import sys
    if "--example" in sys.argv:
        text = Path("days/day12/part1.md").read_text().split("```text\n", 1)[1].split("\n```", 1)[0]
    else:
        text = Path("inputs/day12/puzzle_input.txt").read_text()
    rooms = parse(text)
    depth = int(next((arg for arg in sys.argv[1:] if arg.isdigit()), 8))
    result = solve(rooms, depth)
    if "--example" in sys.argv and depth in (0, 8):
        assert result == {0: 40, 8: 19472200}[depth]
    print(result)
