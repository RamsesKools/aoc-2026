from collections import defaultdict
from fractions import Fraction
from pathlib import Path


def parse_graph(text: str) -> dict[int, set[int]]:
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
    n_nodes = len(adj)
    n = int(round(n_nodes**0.5))
    assert n * n == n_nodes, f"Node count {n_nodes} is not a perfect square"

    corners = [u for u, nbrs in adj.items() if len(nbrs) == 2]
    assert len(corners) == 4, f"Expected 4 corners, found {len(corners)}"

    start = corners[0]
    visited = {start}
    row0 = [start]

    # Pick one neighbor to start row 0
    curr = next(iter(adj[start]))
    row0.append(curr)
    visited.add(curr)

    while len(adj[curr]) != 2:
        nxt_candidates = [v for v in adj[curr] if v not in visited and len(adj[v]) <= 3]
        assert len(nxt_candidates) == 1, f"Ambiguous border step at {curr}: {nxt_candidates}"
        curr = nxt_candidates[0]
        row0.append(curr)
        visited.add(curr)

    assert len(row0) == n, f"Expected row length {n}, got {len(row0)}"

    grid = [row0]
    for r in range(1, n):
        prev_row = grid[r - 1]
        row = []
        for c in range(n):
            above = prev_row[c]
            nxt_candidates = [v for v in adj[above] if v not in visited]
            assert len(nxt_candidates) == 1, f"Ambiguous down step at ({r}, {c}) from {above}: {nxt_candidates}"
            node = nxt_candidates[0]
            row.append(node)
            visited.add(node)
        grid.append(row)

    # Verify all grid edges exist in adj and no extra edges exist
    assert len(visited) == n_nodes
    expected_edges = 0
    for r in range(n):
        for c in range(n):
            u = grid[r][c]
            expected_nbrs = set()
            if r > 0:
                expected_nbrs.add(grid[r - 1][c])
            if r + 1 < n:
                expected_nbrs.add(grid[r + 1][c])
            if c > 0:
                expected_nbrs.add(grid[r][c - 1])
            if c + 1 < n:
                expected_nbrs.add(grid[r][c + 1])
            assert adj[u] == expected_nbrs, f"Mismatch at ({r}, {c}) node {u}"
            expected_edges += len(expected_nbrs)
    assert expected_edges == sum(len(nbrs) for nbrs in adj.values())

    return grid


def solve_part1(text: str) -> int:
    adj = parse_graph(text)
    grid = reconstruct_grid(adj)
    n = len(grid)
    assert n % 2 == 1, f"Grid size {n} is not odd"
    return grid[n // 2][n // 2]


def solve_part2(
    text: str,
    anchors: dict[int, tuple[int, int]],
    target_id: int,
) -> str:
    adj = parse_graph(text)
    grid = reconstruct_grid(adj)

    pos: dict[int, tuple[int, int]] = {}
    for r, row in enumerate(grid):
        for c, node in enumerate(row):
            pos[node] = (r, c)

    ids = list(anchors.keys())
    assert len(ids) == 3
    (r1, c1), (r2, c2), (r3, c3) = (pos[i] for i in ids)
    (x1, y1), (x2, y2), (x3, y3) = (anchors[i] for i in ids)

    # Solve:
    # a * (r2 - r1) + b * (c2 - c1) = x2 - x1
    # a * (r3 - r1) + b * (c3 - c1) = x3 - x1
    dr2, dc2 = r2 - r1, c2 - c1
    dr3, dc3 = r3 - r1, c3 - c1
    det = dr2 * dc3 - dr3 * dc2
    assert det != 0, "Anchor points are collinear"

    dx2, dy2 = x2 - x1, y2 - y1
    dx3, dy3 = x3 - x1, y3 - y1

    a = Fraction(dx2 * dc3 - dx3 * dc2, det)
    b = Fraction(dr2 * dx3 - dr3 * dx2, det)
    d = Fraction(dy2 * dc3 - dy3 * dc2, det)
    e = Fraction(dr2 * dy3 - dr3 * dy2, det)

    # Verify orthogonal transformation with equal step lengths
    assert a * b + d * e == 0, f"Not orthogonal: ({a}, {d}) . ({b}, {e}) != 0"
    assert a * a + d * d == b * b + e * e, f"Not equal lengths: {a*a+d*d} != {b*b+e*e}"

    rt, ct = pos[target_id]
    xt = x1 + a * (rt - r1) + b * (ct - c1)
    yt = y1 + d * (rt - r1) + e * (ct - c1)
    assert xt.denominator == 1 and yt.denominator == 1, f"Non-integer result: {xt}, {yt}"
    return f"{xt.numerator},{yt.numerator}"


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
    assert solve_part1(EXAMPLE) == 6, f"Example Part 1 failed: {solve_part1(EXAMPLE)}"
    ex_part2 = solve_part2(EXAMPLE, {1: (11, 20), 2: (10, 22), 3: (12, 20)}, 7)
    assert ex_part2 == "12,22", f"Example Part 2 failed: {ex_part2}"

    input_path = Path("inputs/day06/puzzle_input.txt")
    text = input_path.read_text()
    ans1 = solve_part1(text)
    print(f"Part 1: {ans1}")

    ans2 = solve_part2(text, {1: (47, 30), 2: (29, 59), 3: (56, 35)}, 2026)
    print(f"Part 2: {ans2}")


if __name__ == "__main__":
    main()
