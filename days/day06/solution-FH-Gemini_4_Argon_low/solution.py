from collections import defaultdict, deque
from pathlib import Path
import math

def parse_input(text: str) -> dict[str, set[str]]:
    adj: dict[str, set[str]] = defaultdict(set)
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        lhs, rhs = line.split("-")
        u = lhs.strip()
        for v in rhs.split(","):
            v = v.strip()
            adj[u].add(v)
            adj[v].add(u)
    return adj

def reconstruct_grid(adj: dict[str, set[str]]) -> list[list[str]]:
    total = len(adj)
    n = math.isqrt(total)
    assert n * n == total, f"Total nodes {total} is not a perfect square"

    corners = [u for u, nbrs in adj.items() if len(nbrs) == 2]
    assert len(corners) == 4, f"Expected 4 corners, got {len(corners)}"

    def bfs_dist(start: str) -> dict[str, int]:
        dist = {start: 0}
        q = deque([start])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1
                    q.append(v)
        return dist

    c0 = corners[0]
    d0 = bfs_dist(c0)
    adj_corners = [c for c in corners if c != c0 and d0[c] == n - 1]
    assert len(adj_corners) == 2, f"Expected 2 corners at distance {n-1}, got {adj_corners}"
    c_top_right = adj_corners[0]
    d_tr = bfs_dist(c_top_right)

    grid: list[list[str | None]] = [[None] * n for _ in range(n)]
    for u in adj:
        d1 = d0[u]
        d2 = d_tr[u]
        r2 = d1 + d2 - (n - 1)
        c2 = d1 - d2 + (n - 1)
        assert r2 % 2 == 0 and c2 % 2 == 0
        r, c = r2 // 2, c2 // 2
        assert 0 <= r < n and 0 <= c < n
        assert grid[r][c] is None
        grid[r][c] = u

    for r in range(n):
        for c in range(n):
            u = grid[r][c]
            assert u is not None
            expected_nbrs = set()
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n:
                    expected_nbrs.add(grid[nr][nc])
            assert adj[u] == expected_nbrs

    return grid  # type: ignore

def solve_part1(grid: list[list[str]]) -> str:
    n = len(grid)
    assert n % 2 == 1, f"Grid size {n} is even, middle is ambiguous"
    mid = n // 2
    return grid[mid][mid]

def solve_part2(
    grid: list[list[str]],
    anchors: dict[str, tuple[int, int]],
    target_id: str,
) -> str:
    pos: dict[str, tuple[int, int]] = {}
    for r, row in enumerate(grid):
        for c, val in enumerate(row):
            pos[val] = (r, c)

    r1, c1 = pos["1"]
    r2, c2 = pos["2"]
    r3, c3 = pos["3"]

    x1, y1 = anchors["1"]
    x2, y2 = anchors["2"]
    x3, y3 = anchors["3"]

    # Solve for affine transformation:
    # X = a * r + b * c + tx
    # Y = d * r + e * c + ty
    dr2, dc2 = r2 - r1, c2 - c1
    dr3, dc3 = r3 - r1, c3 - c1
    det = dr2 * dc3 - dc2 * dr3
    assert det != 0, "Anchor points are collinear!"

    dx2, dy2 = x2 - x1, y2 - y1
    dx3, dy3 = x3 - x1, y3 - y1

    a_num = dx2 * dc3 - dc2 * dx3
    b_num = dr2 * dx3 - dx2 * dr3
    d_num = dy2 * dc3 - dc2 * dy3
    e_num = dr2 * dy3 - dy2 * dr3

    assert a_num % det == 0 and b_num % det == 0
    assert d_num % det == 0 and e_num % det == 0

    a = a_num // det
    b = b_num // det
    d = d_num // det
    e = e_num // det

    # Verify orthogonality and equal step length (flip + rotation, possibly scaled)
    assert a * b + d * e == 0, f"Basis vectors not orthogonal: {(a, d)} and {(b, e)}"
    assert a * a + d * d == b * b + e * e, f"Basis vectors not equal length: {(a, d)} and {(b, e)}"

    tx = x1 - (a * r1 + b * c1)
    ty = y1 - (d * r1 + e * c1)

    for k, (xk, yk) in anchors.items():
        rk, ck = pos[k]
        assert a * rk + b * ck + tx == xk
        assert d * rk + e * ck + ty == yk

    rt, ct = pos[target_id]
    xt = a * rt + b * ct + tx
    yt = d * rt + e * ct + ty
    return f"{xt},{yt}"

EXAMPLE = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3"""

if __name__ == "__main__":
    ex_grid = reconstruct_grid(parse_input(EXAMPLE))
    assert solve_part1(ex_grid) == "6"
    ex_anchors = {"1": (11, 20), "2": (10, 22), "3": (12, 20)}
    assert solve_part2(ex_grid, ex_anchors, "7") == "12,22"

    input_path = Path("inputs/day06/puzzle_input.txt")
    text = input_path.read_text()
    grid = reconstruct_grid(parse_input(text))
    ans1 = solve_part1(grid)
    anchors = {"1": (47, 30), "2": (29, 59), "3": (56, 35)}
    ans2 = solve_part2(grid, anchors, "2026")
    print(f"Part 1: {ans1}")
    print(f"Part 2: {ans2}")
