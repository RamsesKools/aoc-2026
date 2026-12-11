from collections import deque
from fractions import Fraction
from math import isqrt
from pathlib import Path


def parse_graph(text: str) -> dict[int, set[int]]:
    adj: dict[int, set[int]] = {}
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        left, right = line.split("-")
        u = int(left)
        adj.setdefault(u, set())
        for tok in right.split(","):
            v = int(tok)
            adj.setdefault(v, set())
            adj[u].add(v)
            adj[v].add(u)
    return adj


def reconstruct_grid(adj: dict[int, set[int]]) -> list[list[int]]:
    total = len(adj)
    n = isqrt(total)
    if n * n != total:
        raise ValueError(f"Node count {total} is not a perfect square")
    if n == 1:
        return [[next(iter(adj))]]

    corners = [u for u, nbrs in adj.items() if len(nbrs) == 2]
    if len(corners) != 4:
        raise ValueError(f"Expected 4 corners, found {len(corners)}")

    grid = [[-1] * n for _ in range(n)]
    placed: set[int] = set()

    # Place top-left corner and first row
    start = corners[0]
    grid[0][0] = start
    placed.add(start)

    first_nbrs = sorted(adj[start])
    grid[0][1] = first_nbrs[0]
    placed.add(first_nbrs[0])

    for c in range(2, n):
        prev = grid[0][c - 1]
        candidates = [
            v for v in adj[prev]
            if v not in placed and len(adj[v]) <= 3
        ]
        if len(candidates) != 1:
            raise ValueError(
                f"Ambiguous or missing top-row node at (0, {c}): {candidates}"
            )
        grid[0][c] = candidates[0]
        placed.add(candidates[0])

    # Place remaining rows
    for r in range(1, n):
        above = grid[r - 1][0]
        candidates = [v for v in adj[above] if v not in placed]
        if len(candidates) != 1:
            raise ValueError(
                f"Ambiguous or missing first-column node at ({r}, 0): {candidates}"
            )
        grid[r][0] = candidates[0]
        placed.add(candidates[0])

        for c in range(1, n):
            up = grid[r - 1][c]
            left = grid[r][c - 1]
            candidates = [
                v for v in (adj[up] & adj[left]) if v not in placed
            ]
            if len(candidates) != 1:
                raise ValueError(
                    f"Ambiguous or missing node at ({r}, {c}): {candidates}"
                )
            grid[r][c] = candidates[0]
            placed.add(candidates[0])

    # Verify exact graph isomorphism with an n x n grid
    if len(placed) != total:
        raise ValueError("Not all nodes were placed")

    for r in range(n):
        for c in range(n):
            u = grid[r][c]
            expected = set()
            if r > 0:
                expected.add(grid[r - 1][c])
            if r + 1 < n:
                expected.add(grid[r + 1][c])
            if c > 0:
                expected.add(grid[r][c - 1])
            if c + 1 < n:
                expected.add(grid[r][c + 1])
            if adj[u] != expected:
                raise ValueError(
                    f"Adjacency mismatch at ({r}, {c}) node {u}: "
                    f"expected {expected}, got {adj[u]}"
                )

    return grid


def bfs_distances(adj: dict[int, set[int]], start: int) -> dict[int, int]:
    dist = {start: 0}
    q = deque([start])
    while q:
        u = q.popleft()
        d = dist[u] + 1
        for v in adj[u]:
            if v not in dist:
                dist[v] = d
                q.append(v)
    return dist


def solve_part1(text: str) -> int:
    adj = parse_graph(text)
    grid = reconstruct_grid(adj)
    n = len(grid)
    if n % 2 != 1:
        raise ValueError(f"Grid dimension {n} is even; no unique middle light")
    mid = n // 2
    center = grid[mid][mid]

    # Independent cross-check via BFS distances from all 4 corners
    corners = [grid[0][0], grid[0][n - 1], grid[n - 1][0], grid[n - 1][n - 1]]
    corner_dists = [bfs_distances(adj, c) for c in corners]
    bfs_centers = [
        u for u in adj
        if all(d[u] == n - 1 for d in corner_dists)
    ]
    assert bfs_centers == [center], f"BFS cross-check failed: {bfs_centers} != [{center}]"
    return center


def _dihedral_orientations(grid: list[list[int]]) -> list[list[list[int]]]:
    def rot90(g: list[list[int]]) -> list[list[int]]:
        n = len(g)
        return [[g[n - 1 - c][r] for c in range(n)] for r in range(n)]

    def flip_h(g: list[list[int]]) -> list[list[int]]:
        return [row[::-1] for row in g]

    orientations: list[list[list[int]]] = []
    cur = grid
    for _ in range(4):
        orientations.append(cur)
        orientations.append(flip_h(cur))
        cur = rot90(cur)
    return orientations


def solve_part2(
    text: str,
    anchors: dict[int, tuple[int, int]],
    target_id: int,
) -> str:
    adj = parse_graph(text)
    grid = reconstruct_grid(adj)
    n = len(grid)
    pos = {grid[r][c]: (r, c) for r in range(n) for c in range(n)}

    ids = list(anchors.keys())
    if len(ids) != 3:
        raise ValueError("Expected exactly 3 anchor lights")

    r1, c1 = pos[ids[0]]
    r2, c2 = pos[ids[1]]
    r3, c3 = pos[ids[2]]
    x1, y1 = anchors[ids[0]]
    x2, y2 = anchors[ids[1]]
    x3, y3 = anchors[ids[2]]

    dr2, dc2 = r2 - r1, c2 - c1
    dr3, dc3 = r3 - r1, c3 - c1
    det = dr2 * dc3 - dr3 * dc2
    if det == 0:
        raise ValueError("Anchor lights are collinear")

    # Solve dr * U + dc * V = (dx, dy) using exact rationals
    dx2, dy2 = x2 - x1, y2 - y1
    dx3, dy3 = x3 - x1, y3 - y1

    ux = Fraction(dx2 * dc3 - dx3 * dc2, det)
    vx = Fraction(dr2 * dx3 - dr3 * dx2, det)
    uy = Fraction(dy2 * dc3 - dy3 * dc2, det)
    vy = Fraction(dr2 * dy3 - dr3 * dy2, det)

    # Verify similarity transform (orthogonal basis vectors of equal length)
    if ux * vx + uy * vy != 0:
        raise ValueError(f"Non-orthogonal transform: U=({ux},{uy}), V=({vx},{vy})")
    if ux * ux + uy * uy != vx * vx + vy * vy:
        raise ValueError(f"Non-uniform scaling: U=({ux},{uy}), V=({vx},{vy})")

    # Verify all anchors
    for lid, (ax, ay) in anchors.items():
        lr, lc = pos[lid]
        px = x1 + (lr - r1) * ux + (lc - c1) * vx
        py = y1 + (lr - r1) * uy + (lc - c1) * vy
        assert px == ax and py == ay, f"Anchor {lid} mismatch: ({px},{py}) != ({ax},{ay})"

    tr, tc = pos[target_id]
    tx = x1 + (tr - r1) * ux + (tc - c1) * vx
    ty = y1 + (tr - r1) * uy + (tc - c1) * vy
    if tx.denominator != 1 or ty.denominator != 1:
        raise ValueError(f"Non-integer target coordinates: ({tx}, {ty})")
    ans = (tx.numerator, ty.numerator)

    # Independent cross-check via all 8 dihedral orientations (when unit step)
    if ux * ux + uy * uy == 1:
        matches: list[tuple[int, int]] = []
        for g in _dihedral_orientations(grid):
            p = {g[y][x]: (x, y) for y in range(n) for x in range(n)}
            ox = anchors[ids[0]][0] - p[ids[0]][0]
            oy = anchors[ids[0]][1] - p[ids[0]][1]
            if all(
                (p[lid][0] + ox, p[lid][1] + oy) == coords
                for lid, coords in anchors.items()
            ):
                matches.append((p[target_id][0] + ox, p[target_id][1] + oy))
        assert matches == [ans], f"Dihedral cross-check failed: {matches} != [{ans}]"

    return f"{ans[0]},{ans[1]}"


EXAMPLE = """\
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""

PART2_ANCHORS = {
    1: (47, 30),
    2: (29, 59),
    3: (56, 35),
}


def main() -> None:
    assert solve_part1(EXAMPLE) == 6, "Part 1 example failed"
    assert solve_part2(
        EXAMPLE,
        {1: (11, 20), 2: (10, 22), 3: (12, 20)},
        7,
    ) == "12,22", "Part 2 example failed"

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day06" / "puzzle_input.txt"
    text = input_path.read_text()
    adj = parse_graph(text)
    grid = reconstruct_grid(adj)
    p1 = solve_part1(text)
    p2 = solve_part2(text, PART2_ANCHORS, 2026)
    print(f"Grid size: {len(grid)}x{len(grid)} ({len(adj)} lights)")
    print(f"Part 1: {p1}")
    print(f"Part 2: {p2}")


if __name__ == "__main__":
    main()
