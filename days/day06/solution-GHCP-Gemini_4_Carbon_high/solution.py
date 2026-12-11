from __future__ import annotations

import math
from collections import deque
from pathlib import Path

EXAMPLE_INPUT = """\
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""


def parse_graph(text: str) -> dict[str, set[str]]:
    adj: dict[str, set[str]] = {}
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        lhs, rhs = line.split("-", 1)
        u = lhs.strip()
        adj.setdefault(u, set())
        for token in rhs.split(","):
            v = token.strip()
            if not v:
                continue
            adj[u].add(v)
            adj.setdefault(v, set()).add(u)
    return adj


def reconstruct_grid(adj: dict[str, set[str]]) -> list[list[str]]:
    total = len(adj)
    n = math.isqrt(total)
    if n * n != total:
        raise ValueError(f"Node count {total} is not a perfect square")
    if n == 0:
        return []
    if n == 1:
        only = next(iter(adj))
        return [[only]]

    corners = sorted(u for u, nbrs in adj.items() if len(nbrs) == 2)
    if len(corners) != 4:
        raise ValueError(f"Expected 4 corners of degree 2, got {len(corners)}")

    grid: list[list[str]] = [[""] * n for _ in range(n)]
    placed: set[str] = set()

    c0 = corners[0]
    grid[0][0] = c0
    placed.add(c0)

    first_nbrs = sorted(adj[c0])
    grid[0][1] = first_nbrs[0]
    placed.add(first_nbrs[0])

    # Build the rest of row 0: for n >= 3, (0, c) is the unique unplaced
    # neighbor of (0, c - 1) on the boundary (degree <= 3).
    for c in range(2, n):
        prev = grid[0][c - 1]
        candidates = [v for v in adj[prev] if v not in placed and len(adj[v]) <= 3]
        if len(candidates) != 1:
            raise ValueError(f"Ambiguous row-0 step at col {c}: {candidates}")
        nxt = candidates[0]
        grid[0][c] = nxt
        placed.add(nxt)

    # Each subsequent row r is uniquely determined: (r, c) is the sole unplaced
    # neighbor of (r - 1, c).
    for r in range(1, n):
        for c in range(n):
            above = grid[r - 1][c]
            candidates = [v for v in adj[above] if v not in placed]
            if len(candidates) != 1:
                raise ValueError(f"Ambiguous step at ({r}, {c}): {candidates}")
            nxt = candidates[0]
            grid[r][c] = nxt
            placed.add(nxt)

    verify_grid(grid, adj)
    return grid


def verify_grid(grid: list[list[str]], adj: dict[str, set[str]]) -> None:
    n = len(grid)
    if sum(len(row) for row in grid) != len(adj):
        raise ValueError("Grid size mismatch")

    seen = {cell for row in grid for cell in row}
    if seen != set(adj.keys()):
        raise ValueError("Grid nodes do not match graph nodes")

    for r in range(n):
        for c in range(n):
            u = grid[r][c]
            expected: set[str] = set()
            if r > 0:
                expected.add(grid[r - 1][c])
            if r + 1 < n:
                expected.add(grid[r + 1][c])
            if c > 0:
                expected.add(grid[r][c - 1])
            if c + 1 < n:
                expected.add(grid[r][c + 1])
            if adj[u] != expected:
                raise ValueError(f"Adjacency mismatch at ({r}, {c}) node {u}")


def bfs_distances(adj: dict[str, set[str]], start: str) -> dict[str, int]:
    dist = {start: 0}
    q = deque([start])
    while q:
        u = q.popleft()
        du = dist[u]
        for v in adj[u]:
            if v not in dist:
                dist[v] = du + 1
                q.append(v)
    return dist


def solve_part1(text: str) -> str:
    adj = parse_graph(text)
    grid = reconstruct_grid(adj)
    n = len(grid)
    if n % 2 == 0:
        raise ValueError(f"Even grid dimension {n} has no single center cell")
    center = grid[n // 2][n // 2]

    # Independent cross-check via corner distances: center is the unique node at
    # distance (n - 1) from all 4 corners.
    corners = [grid[0][0], grid[0][-1], grid[-1][0], grid[-1][-1]]
    corner_dists = [bfs_distances(adj, c) for c in corners]
    equidistant = [
        u for u in adj if all(d[u] == n - 1 for d in corner_dists)
    ]
    if equidistant != [center]:
        raise ValueError(f"Center cross-check failed: {center} vs {equidistant}")

    return center


AnchorSpec = tuple[str, tuple[int, int]]

PART2_ANCHORS: tuple[AnchorSpec, AnchorSpec, AnchorSpec] = (
    ("1", (47, 30)),
    ("2", (29, 59)),
    ("3", (56, 35)),
)

EXAMPLE_PART2_ANCHORS: tuple[AnchorSpec, AnchorSpec, AnchorSpec] = (
    ("1", (11, 20)),
    ("2", (10, 22)),
    ("3", (12, 20)),
)


def solve_part2(
    text: str,
    anchors: tuple[AnchorSpec, AnchorSpec, AnchorSpec] = PART2_ANCHORS,
    target_id: str = "2026",
) -> str:
    from fractions import Fraction

    adj = parse_graph(text)
    grid = reconstruct_grid(adj)
    pos = {
        grid[r][c]: (r, c)
        for r in range(len(grid))
        for c in range(len(grid[r]))
    }

    (id1, (x1, y1)), (id2, (x2, y2)), (id3, (x3, y3)) = anchors
    r1, c1 = pos[id1]
    r2, c2 = pos[id2]
    r3, c3 = pos[id3]

    dr12, dc12 = r2 - r1, c2 - c1
    dr13, dc13 = r3 - r1, c3 - c1
    det = dr12 * dc13 - dc12 * dr13
    if det == 0:
        raise ValueError("Anchor lights are collinear; orientation is underdetermined")

    dx12, dy12 = x2 - x1, y2 - y1
    dx13, dy13 = x3 - x1, y3 - y1

    ux = Fraction(dc13 * dx12 - dc12 * dx13, det)
    uy = Fraction(dc13 * dy12 - dc12 * dy13, det)
    vx = Fraction(-dr13 * dx12 + dr12 * dx13, det)
    vy = Fraction(-dr13 * dy12 + dr12 * dy13, det)

    # Verify orthogonal square-grid geometry: u . v == 0 and |u|^2 == |v|^2 > 0
    if ux * vx + uy * vy != 0:
        raise ValueError(f"Basis vectors not orthogonal: u=({ux}, {uy}), v=({vx}, {vy})")
    norm_u = ux * ux + uy * uy
    norm_v = vx * vx + vy * vy
    if norm_u != norm_v or norm_u <= 0:
        raise ValueError(f"Basis vectors do not have equal positive length: {norm_u} vs {norm_v}")

    x0 = Fraction(x1) - r1 * ux - c1 * vx
    y0 = Fraction(y1) - r1 * uy - c1 * vy

    def map_rc(r: int, c: int) -> tuple[int, int]:
        px = x0 + r * ux + c * vx
        py = y0 + r * uy + c * vy
        if px.denominator != 1 or py.denominator != 1:
            raise ValueError(f"Non-integer coordinates ({px}, {py}) at grid ({r}, {c})")
        return int(px), int(py)

    for anchor_id, expected_xy in anchors:
        ar, ac = pos[anchor_id]
        if map_rc(ar, ac) != expected_xy:
            raise ValueError(f"Anchor {anchor_id} mismatch: {map_rc(ar, ac)} != {expected_xy}")

    tr, tc = pos[target_id]
    tx, ty = map_rc(tr, tc)
    return f"{tx},{ty}"


def run_tests() -> None:
    assert solve_part1(EXAMPLE_INPUT) == "6"
    assert solve_part2(EXAMPLE_INPUT, EXAMPLE_PART2_ANCHORS, target_id="7") == "12,22"


def main() -> None:
    run_tests()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day06" / "puzzle_input.txt"
    text = input_path.read_text(encoding="utf-8")
    print(f"Part 1: {solve_part1(text)}")
    print(f"Part 2: {solve_part2(text)}")


if __name__ == "__main__":
    main()
