from collections import defaultdict, deque
from fractions import Fraction
from math import isqrt
from pathlib import Path

EXAMPLE = """\
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""


def parse_graph(text: str) -> dict[str, set[str]]:
    adj: dict[str, set[str]] = defaultdict(set)
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        left, right = line.split("-", 1)
        u = left.strip()
        for v in right.split(","):
            v = v.strip()
            if u == v:
                raise ValueError(f"Self-loop on {u}")
            adj[u].add(v)
            adj[v].add(u)
    return dict(adj)


def bfs_distances(adj: dict[str, set[str]], start: str) -> dict[str, int]:
    dist = {start: 0}
    queue = deque([start])
    while queue:
        u = queue.popleft()
        du = dist[u]
        for v in adj[u]:
            if v not in dist:
                dist[v] = du + 1
                queue.append(v)
    return dist


def reconstruct_grid(adj: dict[str, set[str]]) -> list[list[str]]:
    total = len(adj)
    if total == 1:
        only = next(iter(adj))
        return [[only]]

    n = isqrt(total)
    if n * n != total:
        raise ValueError(f"Node count {total} is not a perfect square")

    corners = sorted(u for u, nbrs in adj.items() if len(nbrs) == 2)
    if len(corners) != 4:
        raise ValueError(f"Expected 4 corners of degree 2, got {len(corners)}: {corners}")

    c00 = corners[0]
    d00 = bfs_distances(adj, c00)
    if len(d00) != total:
        raise ValueError(f"Graph is disconnected: reached {len(d00)} of {total} nodes")

    adj_corners = [c for c in corners[1:] if d00[c] == n - 1]
    if len(adj_corners) != 2:
        raise ValueError(f"Expected 2 corners at distance {n - 1}, got {adj_corners}")

    c0n = adj_corners[0]
    d0n = bfs_distances(adj, c0n)

    grid: list[list[str | None]] = [[None] * n for _ in range(n)]
    for u in adj:
        r2 = d00[u] + d0n[u] - (n - 1)
        c2 = d00[u] - d0n[u] + (n - 1)
        if r2 % 2 != 0 or c2 % 2 != 0:
            raise ValueError(f"Non-integer coordinates for node {u}")
        r, c = r2 // 2, c2 // 2
        if not (0 <= r < n and 0 <= c < n):
            raise ValueError(f"Out-of-bounds coordinates {(r, c)} for node {u}")
        if grid[r][c] is not None:
            raise ValueError(f"Duplicate cell {(r, c)} for {u} and {grid[r][c]}")
        grid[r][c] = u

    # Verify exact graph isomorphism with the N x N grid
    result: list[list[str]] = [[cell for cell in row if cell is not None] for row in grid]
    for r in range(n):
        for c in range(n):
            u = result[r][c]
            expected_nbrs = set()
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n:
                    expected_nbrs.add(result[nr][nc])
            if adj[u] != expected_nbrs:
                raise ValueError(f"Adjacency mismatch at {(r, c)} node {u}")

    return result


def solve_part1(text: str) -> str:
    adj = parse_graph(text)
    grid = reconstruct_grid(adj)
    n = len(grid)
    if n % 2 == 0:
        raise ValueError(f"Grid side length {n} is even; no unique middle light")
    mid = n // 2
    return grid[mid][mid]


def solve_part2(
    text: str,
    anchors: dict[str, tuple[int, int]],
    target_id: str,
) -> str:
    adj = parse_graph(text)
    grid = reconstruct_grid(adj)
    n = len(grid)
    pos = {grid[r][c]: (r, c) for r in range(n) for c in range(n)}

    anchor_items = list(anchors.items())
    if len(anchor_items) < 3:
        raise ValueError("Need at least 3 anchor lights to fix orientation")

    (id0, (x0, y0)), (id1, (x1, y1)), (id2, (x2, y2)) = anchor_items[:3]
    r0, c0 = pos[id0]
    dr1, dc1 = pos[id1][0] - r0, pos[id1][1] - c0
    dr2, dc2 = pos[id2][0] - r0, pos[id2][1] - c0

    det = dr1 * dc2 - dc1 * dr2
    if det == 0:
        raise ValueError("Anchor lights are collinear")

    dx1, dy1 = x1 - x0, y1 - y0
    dx2, dy2 = x2 - x0, y2 - y0

    ux = Fraction(dx1 * dc2 - dc1 * dx2, det)
    uy = Fraction(dy1 * dc2 - dc1 * dy2, det)
    vx = Fraction(dr1 * dx2 - dx1 * dr2, det)
    vy = Fraction(dr1 * dy2 - dy1 * dr2, det)

    # Verify orthogonal square grid vectors of equal positive length
    if ux * vx + uy * vy != 0:
        raise ValueError(f"Basis vectors u={(ux, uy)} and v={(vx, vy)} are not orthogonal")
    len_u2 = ux * ux + uy * uy
    len_v2 = vx * vx + vy * vy
    if len_u2 == 0 or len_u2 != len_v2:
        raise ValueError(f"Basis vectors have unequal or zero squared lengths: {len_u2} vs {len_v2}")

    ox = Fraction(x0) - r0 * ux - c0 * vx
    oy = Fraction(y0) - r0 * uy - c0 * vy

    for aid, (ax, ay) in anchor_items:
        ar, ac = pos[aid]
        if ox + ar * ux + ac * vx != ax or oy + ar * uy + ac * vy != ay:
            raise ValueError(f"Anchor {aid} did not match target {(ax, ay)}")

    tr, tc = pos[target_id]
    tx = ox + tr * ux + tc * vx
    ty = oy + tr * uy + tc * vy
    if tx.denominator != 1 or ty.denominator != 1:
        raise ValueError(f"Non-integer target coordinates {(tx, ty)}")

    return f"{int(tx)},{int(ty)}"


def main() -> None:
    example_p1 = solve_part1(EXAMPLE)
    assert example_p1 == "6", f"Expected '6', got {example_p1!r}"

    example_p2 = solve_part2(
        EXAMPLE,
        anchors={"1": (11, 20), "2": (10, 22), "3": (12, 20)},
        target_id="7",
    )
    assert example_p2 == "12,22", f"Expected '12,22', got {example_p2!r}"

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day06" / "puzzle_input.txt"
    puzzle_text = input_path.read_text()
    part1 = solve_part1(puzzle_text)
    part2 = solve_part2(
        puzzle_text,
        anchors={"1": (47, 30), "2": (29, 59), "3": (56, 35)},
        target_id="2026",
    )
    print(f"Part 1: {part1}")
    print(f"Part 2: {part2}")


if __name__ == "__main__":
    main()
