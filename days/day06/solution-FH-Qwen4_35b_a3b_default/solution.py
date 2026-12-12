#!/usr/bin/env python3
"""Day 6: Obscured Airfield.

Part One: rebuild the square grid of lights from the wire connections and
report the ID of the light exactly in the middle.

Part Two: orient the grid so that lights 1, 2 and 3 land on their required
coordinates, then report the coordinates of light 2026.

Strategy
--------
A square grid graph has exactly four corner lights (degree 2), border lights
of degree 3 and interior lights of degree 4.  BFS gives shortest path
distances, from which each light's (row, col) is reconstructed; the
reconstruction is verified against the wires, so we know the grid is right.

For Part Two the orientation is a dihedral transform (4 rotations x 2
reflections) plus a translation.  The three pinned lights over-determine it,
so we enumerate all 8 transforms and keep only those placing all three lights
exactly -- in both the puzzle example and the real input exactly one survives.
"""

import itertools
from collections import deque
from pathlib import Path

INPUT = Path(__file__).resolve().parents[3] / "inputs" / "day06" / "puzzle_input.txt"

EXAMPLE = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""

EXAMPLE_TARGETS = {1: (11, 20), 2: (10, 22), 3: (12, 20)}
REAL_TARGETS = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
WANTED = 2026


def parse_manual(text: str) -> dict[int, set[int]]:
    """Parse the instruction manual into an undirected adjacency map."""
    adj: dict[int, set[int]] = {}

    def add(a: int, b: int) -> None:
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)

    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        left, right = line.split("-")
        a = int(left)
        for token in right.split(","):
            token = token.strip()
            if token:
                add(a, int(token))
    return adj


def bfs(adj: dict[int, set[int]], start: int) -> dict[int, int]:
    """Breadth-first shortest path distances from `start`."""
    dist = {start: 0}
    q = deque([start])
    while q:
        v = q.popleft()
        for w in adj[v]:
            if w not in dist:
                dist[w] = dist[v] + 1
                q.append(w)
    return dist


def build_grid(text: str) -> tuple[dict[int, set[int]], dict[int, tuple[int, int]], int]:
    """Rebuild the (row, col) coordinate of every light from the wires."""
    adj = parse_manual(text)
    nodes = set(adj)
    n = round(len(nodes) ** 0.5)
    assert n * n == len(nodes), "grid is not square"

    corners = sorted(v for v in adj if len(adj[v]) == 2)
    assert len(corners) == 4, f"expected 4 corners, got {len(corners)}"

    dists = {c: bfs(adj, c) for c in corners}

    origin = corners[0]
    adjacent = [c for c in corners[1:] if dists[origin][c] == n - 1]
    opposite = [c for c in corners[1:] if dists[origin][c] == 2 * (n - 1)]
    assert len(adjacent) == 2 and len(opposite) == 1
    axis_corner = adjacent[0]

    coords: dict[int, tuple[int, int]] = {}
    for v in nodes:
        row = (dists[origin][v] - dists[axis_corner][v] + n - 1) // 2
        coords[v] = (row, dists[origin][v] - row)

    # The coordinates must be a permutation of the full n x n grid ...
    assert len(set(coords.values())) == len(nodes)
    rows = [r for r, _ in coords.values()]
    cols = [c for _, c in coords.values()]
    assert (min(rows), max(rows), min(cols), max(cols)) == (0, n - 1, 0, n - 1)

    # ... and each light's neighbours must be exactly its grid neighbours.
    at = {pos: v for v, pos in coords.items()}
    for v, (r, c) in coords.items():
        expected = {at[(r + dr, c + dc)]
                    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= r + dr < n and 0 <= c + dc < n}
        assert adj[v] == expected, f"grid mismatch at {v}"

    return adj, coords, n


def transforms() -> list:
    """The 8 orthonormal transforms of the square lattice (dihedral group D4)."""
    out = []
    for refl in (False, True):
        for k in range(4):
            def make(k=k, refl=refl):
                def t(p: tuple[int, int]) -> tuple[int, int]:
                    r, c = p
                    if refl:
                        c = -c
                    for _ in range(k):
                        r, c = c, -r
                    return (r, c)
                return t
            out.append(make())
    return out


def part_one(text: str) -> int:
    """ID of the light exactly in the middle of the grid."""
    _, coords, n = build_grid(text)
    at = {pos: v for v, pos in coords.items()}
    return at[(n // 2, n // 2)]


def part_two(text: str, targets: dict[int, tuple[int, int]], wanted: int) -> tuple[int, int]:
    """Coordinates of `wanted` once the grid is pinned by the target lights."""
    adj, coords, _ = build_grid(text)

    for light in (*targets, wanted):
        assert light in coords, f"light {light} is missing from the grid"

    # Sanity: lights on a grid are as far apart in the graph as they are in
    # Manhattan distance; the pins must agree with that.
    def manhattan(p: tuple[int, int], q: tuple[int, int]) -> int:
        return abs(p[0] - q[0]) + abs(p[1] - q[1])

    lights = sorted(targets)
    for a, b in itertools.combinations(lights, 2):
        assert manhattan(targets[a], targets[b]) == manhattan(coords[a], coords[b]), \
            f"pins {a} and {b} are not lattice-consistent"

    anchor = lights[0]
    anchor_src = coords[anchor]
    anchor_dst = targets[anchor]

    solutions: set[tuple[int, int]] = set()
    for t in transforms():
        offset = (anchor_dst[0] - t(anchor_src)[0], anchor_dst[1] - t(anchor_src)[1])
        if all((t(coords[v])[0] + offset[0], t(coords[v])[1] + offset[1]) == targets[v]
               for v in lights):
            p = t(coords[wanted])
            solutions.add((p[0] + offset[0], p[1] + offset[1]))

    assert len(solutions) == 1, f"expected a unique orientation, got {solutions}"
    return solutions.pop()


def self_test() -> None:
    """Check both parts against the puzzle's own worked example."""
    assert part_one(EXAMPLE) == 6, "part one example failed"
    got = part_two(EXAMPLE, EXAMPLE_TARGETS, 7)
    assert got == (12, 22), f"part two example failed: {got}"


def main() -> None:
    self_test()
    text = INPUT.read_text()
    print("Part One:", part_one(text))
    print("Part Two:", part_two(text, REAL_TARGETS, WANTED))


if __name__ == "__main__":
    main()
