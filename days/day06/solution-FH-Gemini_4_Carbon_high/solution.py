from collections import defaultdict, deque
from fractions import Fraction
from math import isqrt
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


def parse_graph(text: str) -> dict[int, set[int]]:
    adj: dict[int, set[int]] = defaultdict(set)
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        left, right = line.split("-")
        u = int(left)
        for v_str in right.split(","):
            v = int(v_str)
            adj[u].add(v)
            adj[v].add(u)
    return dict(adj)


def reconstruct_grid(adj: dict[int, set[int]]) -> list[list[int]]:
    num_nodes = len(adj)
    n = isqrt(num_nodes)
    if n * n != num_nodes:
        raise ValueError(f"Expected square grid, got {num_nodes} nodes")

    if n == 1:
        only_node = next(iter(adj))
        return [[only_node]]

    corners = [u for u, nbrs in adj.items() if len(nbrs) == 2]
    if len(corners) != 4 and n >= 3:
        raise ValueError(f"Expected 4 corners, got {len(corners)}")

    grid = [[0] * n for _ in range(n)]
    c0 = sorted(corners)[0]
    c0_nbrs = sorted(adj[c0])
    grid[0][0] = c0
    grid[0][1] = c0_nbrs[0]

    if n == 2:
        grid[1][0] = c0_nbrs[1]
        common = (adj[grid[0][1]] & adj[grid[1][0]]) - {c0}
        if len(common) != 1:
            raise ValueError("Invalid 2x2 grid")
        grid[1][1] = next(iter(common))
    else:
        placed = {grid[0][0], grid[0][1]}
        for c in range(2, n):
            candidates = [
                v for v in adj[grid[0][c - 1]] if v not in placed and len(adj[v]) <= 3
            ]
            if len(candidates) != 1:
                raise ValueError(
                    f"Expected 1 boundary candidate at (0, {c}), got {candidates}"
                )
            grid[0][c] = candidates[0]
            placed.add(grid[0][c])

        for r in range(1, n):
            for c in range(n):
                candidates = [v for v in adj[grid[r - 1][c]] if v not in placed]
                if len(candidates) != 1:
                    raise ValueError(
                        f"Expected 1 candidate at ({r}, {c}), got {candidates}"
                    )
                grid[r][c] = candidates[0]
                placed.add(grid[r][c])

    validate_grid(grid, adj)
    return grid


def validate_grid(grid: list[list[int]], adj: dict[int, set[int]]) -> None:
    n = len(grid)
    seen = {u for row in grid for u in row}
    if len(seen) != n * n or seen != set(adj.keys()):
        raise ValueError("Grid nodes do not match input graph nodes")

    expected_edges = 0
    for r in range(n):
        for c in range(n):
            u = grid[r][c]
            grid_nbrs = set()
            if r > 0:
                grid_nbrs.add(grid[r - 1][c])
            if r + 1 < n:
                grid_nbrs.add(grid[r + 1][c])
            if c > 0:
                grid_nbrs.add(grid[r][c - 1])
            if c + 1 < n:
                grid_nbrs.add(grid[r][c + 1])
            if adj[u] != grid_nbrs:
                raise ValueError(
                    f"Adjacency mismatch at ({r}, {c}) node {u}: {adj[u]} vs {grid_nbrs}"
                )
            expected_edges += len(grid_nbrs)

    actual_edges = sum(len(nbrs) for nbrs in adj.values())
    if expected_edges != actual_edges:
        raise ValueError("Total edge count mismatch")


def bfs_distances(adj: dict[int, set[int]], start: int) -> dict[int, int]:
    dist = {start: 0}
    q = deque([start])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist


def solve_part1(text: str) -> int:
    adj = parse_graph(text)
    grid = reconstruct_grid(adj)
    n = len(grid)
    if n % 2 != 1:
        raise ValueError(f"Grid side length {n} is even; no unique center light")
    center = grid[n // 2][n // 2]

    corners = [u for u, nbrs in adj.items() if len(nbrs) == 2]
    corner_dists = [bfs_distances(adj, c) for c in corners]
    equidistant_centers = [
        u for u in adj if all(d[u] == n - 1 for d in corner_dists)
    ]
    if equidistant_centers != [center]:
        raise ValueError(
            f"Center check mismatch: grid={center}, bfs={equidistant_centers}"
        )

    return center


def solve_part2(
    text: str,
    anchors: dict[int, tuple[int, int]],
    target_id: int,
) -> str:
    adj = parse_graph(text)
    grid = reconstruct_grid(adj)
    n = len(grid)
    pos = {grid[r][c]: (r, c) for r in range(n) for c in range(n)}

    anchor_ids = list(anchors.keys())
    if len(anchor_ids) < 3:
        raise ValueError("Need at least 3 anchor lights to orient the grid")

    id1, id2, id3 = anchor_ids[:3]
    r1, c1 = pos[id1]
    r2, c2 = pos[id2]
    r3, c3 = pos[id3]
    x1, y1 = anchors[id1]
    x2, y2 = anchors[id2]
    x3, y3 = anchors[id3]

    dr2, dc2 = r2 - r1, c2 - c1
    dr3, dc3 = r3 - r1, c3 - c1
    det = dr2 * dc3 - dc2 * dr3
    if det == 0:
        raise ValueError("Anchor lights are collinear")

    dx2, dy2 = x2 - x1, y2 - y1
    dx3, dy3 = x3 - x1, y3 - y1

    # Solve [dr2 dc2; dr3 dc3] * [a b; c d] = [dx2 dy2; dx3 dy3]
    # where x - x1 = a*(r - r1) + c*(col - c1)
    #       y - y1 = b*(r - r1) + d*(col - c1)
    a = Fraction(dx2 * dc3 - dc2 * dx3, det)
    c = Fraction(dr2 * dx3 - dx2 * dr3, det)
    b = Fraction(dy2 * dc3 - dc2 * dy3, det)
    d = Fraction(dr2 * dy3 - dy2 * dr3, det)

    # Verify the linear map is an orthogonal similarity (squares stay squares)
    norm_r = a * a + b * b
    norm_c = c * c + d * d
    dot_rc = a * c + b * d
    if norm_r != norm_c or dot_rc != 0 or norm_r == 0:
        raise ValueError(
            f"Transformation is not a square-preserving similarity: "
            f"a={a}, b={b}, c={c}, d={d}"
        )

    def transform(r: int, col: int) -> tuple[int, int]:
        tx = x1 + a * (r - r1) + c * (col - c1)
        ty = y1 + b * (r - r1) + d * (col - c1)
        if tx.denominator != 1 or ty.denominator != 1:
            raise ValueError(f"Non-integer coordinates {(tx, ty)} at {(r, col)}")
        return int(tx), int(ty)

    for aid, expected_xy in anchors.items():
        actual_xy = transform(*pos[aid])
        if actual_xy != expected_xy:
            raise ValueError(
                f"Anchor {aid} mismatch: expected {expected_xy}, got {actual_xy}"
            )

    target_x, target_y = transform(*pos[target_id])

    # If axis-aligned unit grid (norm_r == 1), cross-check via raw BFS Manhattan distances
    if norm_r == 1 and {abs(a), abs(c)} == {0, 1}:
        dists_from_target = bfs_distances(adj, target_id)
        for aid, (ax, ay) in anchors.items():
            manhattan = abs(target_x - ax) + abs(target_y - ay)
            if dists_from_target[aid] != manhattan:
                raise ValueError(
                    f"Manhattan check failed for anchor {aid}: "
                    f"bfs={dists_from_target[aid]} vs manhattan={manhattan}"
                )

    return f"{target_x},{target_y}"


def main() -> None:
    example_p1 = solve_part1(EXAMPLE_INPUT)
    assert example_p1 == 6, f"Expected 6 on example Part 1, got {example_p1}"

    example_p2 = solve_part2(
        EXAMPLE_INPUT,
        anchors={1: (11, 20), 2: (10, 22), 3: (12, 20)},
        target_id=7,
    )
    assert example_p2 == "12,22", f"Expected 12,22 on example Part 2, got {example_p2}"

    input_path = (
        Path(__file__).resolve().parents[3] / "inputs" / "day06" / "puzzle_input.txt"
    )
    puzzle_text = input_path.read_text(encoding="utf-8")

    part1_ans = solve_part1(puzzle_text)
    part2_ans = solve_part2(
        puzzle_text,
        anchors={1: (47, 30), 2: (29, 59), 3: (56, 35)},
        target_id=2026,
    )
    print(f"Part 1: {part1_ans}")
    print(f"Part 2: {part2_ans}")


if __name__ == "__main__":
    main()
