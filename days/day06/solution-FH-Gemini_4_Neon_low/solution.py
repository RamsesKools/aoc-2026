from collections import defaultdict
from fractions import Fraction
from math import isqrt
from pathlib import Path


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
    return adj


def reconstruct_grid(adj: dict[int, set[int]]) -> list[list[int]]:
    total = len(adj)
    n = isqrt(total)
    assert n * n == total, f"Expected square number of nodes, got {total}"
    if n == 1:
        return [[next(iter(adj))]]

    corners = [u for u, nbrs in adj.items() if len(nbrs) == 2]
    assert len(corners) == 4, f"Expected 4 corners, got {len(corners)}"

    grid = [[-1] * n for _ in range(n)]
    visited: set[int] = set()

    # Place (0, 0) and its two neighbors (0, 1) and (1, 0)
    start = corners[0]
    n1, n2 = sorted(adj[start])
    grid[0][0] = start
    grid[0][1] = n1
    grid[1][0] = n2
    visited.update([start, n1, n2])

    # Fill rest of row 0
    for c in range(2, n):
        prev = grid[0][c - 1]
        candidates = [u for u in adj[prev] if u not in visited and len(adj[u]) <= 3]
        assert len(candidates) == 1, f"Row 0 col {c}: expected 1 candidate, got {candidates}"
        grid[0][c] = candidates[0]
        visited.add(candidates[0])

    # Fill remaining rows
    for r in range(1, n):
        if r > 1:
            prev = grid[r - 1][0]
            candidates = [u for u in adj[prev] if u not in visited]
            assert len(candidates) == 1, f"Row {r} col 0: expected 1 candidate, got {candidates}"
            grid[r][0] = candidates[0]
            visited.add(candidates[0])

        for c in range(1, n):
            up = grid[r - 1][c]
            left = grid[r][c - 1]
            candidates = [u for u in (adj[up] & adj[left]) if u not in visited]
            assert len(candidates) == 1, f"Row {r} col {c}: expected 1 candidate, got {candidates}"
            grid[r][c] = candidates[0]
            visited.add(candidates[0])

    assert len(visited) == total

    # Verify all edges match exactly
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
            assert adj[u] == expected, f"Edge mismatch at ({r}, {c}) node {u}"

    return grid


def solve_part1(grid: list[list[int]]) -> int:
    n = len(grid)
    assert n % 2 == 1, f"Expected odd grid size, got {n}"
    return grid[n // 2][n // 2]


def solve_part2(
    grid: list[list[int]],
    anchors: dict[int, tuple[int, int]],
    target_id: int,
) -> tuple[int, int]:
    pos: dict[int, tuple[int, int]] = {}
    for r, row in enumerate(grid):
        for c, val in enumerate(row):
            pos[val] = (r, c)

    ids = list(anchors.keys())
    assert len(ids) == 3
    p0 = pos[ids[0]]
    p1 = pos[ids[1]]
    p2 = pos[ids[2]]

    q0 = anchors[ids[0]]
    q1 = anchors[ids[1]]
    q2 = anchors[ids[2]]

    # Solve affine transformation M * (p - p0) = (q - q0)
    dr1, dc1 = p1[0] - p0[0], p1[1] - p0[1]
    dr2, dc2 = p2[0] - p0[0], p2[1] - p0[1]
    det = dr1 * dc2 - dc1 * dr2
    assert det != 0, "Anchor points are collinear"

    dx1, dy1 = q1[0] - q0[0], q1[1] - q0[1]
    dx2, dy2 = q2[0] - q0[0], q2[1] - q0[1]

    # Basis vectors u = M*(1,0), v = M*(0,1)
    # dr1*u + dc1*v = (dx1, dy1)
    # dr2*u + dc2*v = (dx2, dy2)
    ux = Fraction(dx1 * dc2 - dx2 * dc1, det)
    uy = Fraction(dy1 * dc2 - dy2 * dc1, det)
    vx = Fraction(dr1 * dx2 - dr2 * dx1, det)
    vy = Fraction(dr1 * dy2 - dr2 * dy1, det)

    # Verify orthogonality and equal length (square grid)
    assert ux * vx + uy * vy == 0, f"Basis vectors not orthogonal: ({ux},{uy}) . ({vx},{vy})"
    assert ux * ux + uy * uy == vx * vx + vy * vy, "Basis vectors not equal length"

    tr, tc = pos[target_id]
    dr, dc = tr - p0[0], tc - p0[1]
    tx = q0[0] + dr * ux + dc * vx
    ty = q0[1] + dr * uy + dc * vy
    assert tx.denominator == 1 and ty.denominator == 1, f"Non-integer result: ({tx}, {ty})"
    return int(tx), int(ty)


EXAMPLE = """\
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""


def main() -> None:
    ex_grid = reconstruct_grid(parse_input(EXAMPLE))
    ex_p1 = solve_part1(ex_grid)
    assert ex_p1 == 6, f"Example Part 1 failed: {ex_p1}"
    print(f"Example Part 1: {ex_p1}")

    ex_p2 = solve_part2(
        ex_grid,
        {1: (11, 20), 2: (10, 22), 3: (12, 20)},
        target_id=7,
    )
    assert ex_p2 == (12, 22), f"Example Part 2 failed: {ex_p2}"
    print(f"Example Part 2: {ex_p2[0]},{ex_p2[1]}")

    input_path = Path("inputs/day06/puzzle_input.txt")
    text = input_path.read_text()
    grid = reconstruct_grid(parse_input(text))
    p1 = solve_part1(grid)
    print(f"Part 1: {p1}")

    p2 = solve_part2(
        grid,
        {1: (47, 30), 2: (29, 59), 3: (56, 35)},
        target_id=2026,
    )
    print(f"Part 2: {p2[0]},{p2[1]}")


if __name__ == "__main__":
    main()
