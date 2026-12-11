from collections import defaultdict
from fractions import Fraction
from pathlib import Path
import math


def parse_input(text: str) -> dict[int, set[int]]:
    adj: dict[int, set[int]] = defaultdict(set)
    for line in text.strip().splitlines():
        line = line.strip()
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
    total = len(adj)
    n = math.isqrt(total)
    if n * n != total:
        raise ValueError(f"Expected square number of nodes, got {total}")
    if n == 1:
        only = next(iter(adj))
        return [[only]]

    corners = [u for u, ns in adj.items() if len(ns) == 2]
    if len(corners) != 4:
        raise ValueError(f"Expected 4 corners, got {len(corners)}")

    grid = [[-1] * n for _ in range(n)]
    placed: set[int] = set()

    start = corners[0]
    n0, n1 = sorted(adj[start])
    grid[0][0] = start
    grid[0][1] = n0
    grid[1][0] = n1
    placed.update((start, n0, n1))

    # Trace top row (r = 0)
    for c in range(1, n - 1):
        curr = grid[0][c]
        candidates = [v for v in adj[curr] if v not in placed and len(adj[v]) <= 3]
        if len(candidates) != 1:
            raise ValueError(f"Ambiguous top-row step at (0, {c}): {candidates}")
        nxt = candidates[0]
        grid[0][c + 1] = nxt
        placed.add(nxt)

    # Trace left column (c = 0)
    for r in range(1, n - 1):
        curr = grid[r][0]
        candidates = [v for v in adj[curr] if v not in placed and len(adj[v]) <= 3]
        if len(candidates) != 1:
            raise ValueError(f"Ambiguous left-col step at ({r}, 0): {candidates}")
        nxt = candidates[0]
        grid[r + 1][0] = nxt
        placed.add(nxt)

    # Fill interior and remaining edges by common neighbors of (r-1, c) and (r, c-1)
    for r in range(1, n):
        for c in range(1, n):
            up = grid[r - 1][c]
            left = grid[r][c - 1]
            candidates = (adj[up] & adj[left]) - placed
            if len(candidates) != 1:
                raise ValueError(f"Ambiguous cell at ({r}, {c}): {candidates}")
            node = next(iter(candidates))
            grid[r][c] = node
            placed.add(node)

    verify_grid(grid, adj)
    return grid


def verify_grid(grid: list[list[int]], adj: dict[int, set[int]]) -> None:
    n = len(grid)
    seen: set[int] = set()
    edge_count = 0
    for r in range(n):
        for c in range(n):
            u = grid[r][c]
            assert u not in seen, f"Duplicate node {u}"
            seen.add(u)
            expected_neighbors = set()
            if r > 0:
                expected_neighbors.add(grid[r - 1][c])
            if r + 1 < n:
                expected_neighbors.add(grid[r + 1][c])
            if c > 0:
                expected_neighbors.add(grid[r][c - 1])
            if c + 1 < n:
                expected_neighbors.add(grid[r][c + 1])
            assert adj[u] == expected_neighbors, (
                f"Neighbor mismatch at ({r}, {c}) node {u}: "
                f"expected {expected_neighbors}, got {adj[u]}"
            )
            edge_count += len(expected_neighbors)
    assert len(seen) == len(adj)
    assert edge_count == sum(len(ns) for ns in adj.values())


def solve_part1(text: str) -> int:
    adj = parse_input(text)
    grid = reconstruct_grid(adj)
    n = len(grid)
    assert n % 2 == 1, f"Expected odd grid dimension for unique middle, got {n}"
    return grid[n // 2][n // 2]


def solve_part2(
    text: str,
    anchors: dict[int, tuple[int, int]],
    target_id: int = 2026,
) -> str:
    adj = parse_input(text)
    grid = reconstruct_grid(adj)
    pos = {val: (r, c) for r, row in enumerate(grid) for c, val in enumerate(row)}

    ids = list(anchors.keys())
    assert len(ids) == 3
    r1, c1 = pos[ids[0]]
    r2, c2 = pos[ids[1]]
    r3, c3 = pos[ids[2]]

    x1, y1 = anchors[ids[0]]
    x2, y2 = anchors[ids[1]]
    x3, y3 = anchors[ids[2]]

    dr1, dc1 = r2 - r1, c2 - c1
    dr2, dc2 = r3 - r1, c3 - c1
    det = dr1 * dc2 - dc1 * dr2
    if det == 0:
        raise ValueError("Anchor lights are collinear; orientation is ambiguous")

    dx1, dy1 = x2 - x1, y2 - y1
    dx2, dy2 = x3 - x1, y3 - y1

    rt, ct = pos[target_id]
    drt, dct = rt - r1, ct - c1

    # Express (drt, dct) = alpha * (dr1, dc1) + beta * (dr2, dc2)
    alpha = Fraction(drt * dc2 - dct * dr2, det)
    beta = Fraction(dr1 * dct - dc1 * drt, det)

    xt = x1 + alpha * dx1 + beta * dx2
    yt = y1 + alpha * dy1 + beta * dy2
    assert xt.denominator == 1 and yt.denominator == 1, f"Non-integer coords: {xt}, {yt}"
    return f"{xt.numerator},{yt.numerator}"


def main() -> None:
    example = """\
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""
    assert solve_part1(example) == 6
    assert solve_part2(example, {1: (11, 20), 2: (10, 22), 3: (12, 20)}, target_id=7) == "12,22"

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day06" / "puzzle_input.txt"
    puzzle_text = input_path.read_text(encoding="utf-8")
    part1_answer = solve_part1(puzzle_text)
    part2_answer = solve_part2(
        puzzle_text,
        {1: (47, 30), 2: (29, 59), 3: (56, 35)},
        target_id=2026,
    )
    print(f"Part 1: {part1_answer}")
    print(f"Part 2: {part2_answer}")


if __name__ == "__main__":
    main()
