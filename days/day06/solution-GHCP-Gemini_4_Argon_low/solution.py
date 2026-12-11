from collections import defaultdict, deque
import math
from pathlib import Path


def parse_input(text: str) -> dict[str, set[str]]:
    adj: dict[str, set[str]] = defaultdict(set)
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        left, right = line.split("-", 1)
        u = left.strip()
        for v in right.split(","):
            v = v.strip()
            if v:
                adj[u].add(v)
                adj[v].add(u)
    return adj


def reconstruct_grid(adj: dict[str, set[str]]) -> list[list[str]]:
    total_nodes = len(adj)
    n = math.isqrt(total_nodes)
    assert n * n == total_nodes, f"Total nodes {total_nodes} is not a perfect square"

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

    side_corners = [c for c in corners if d0[c] == n - 1]
    assert len(side_corners) == 2, f"Expected 2 side corners at distance {n - 1}, got {len(side_corners)}"
    c1 = side_corners[0]
    d1 = bfs_dist(c1)

    grid: list[list[str | None]] = [[None] * n for _ in range(n)]
    for u in adj:
        # d0[u] = r + c
        # d1[u] = r + (n - 1 - c)
        r2 = d0[u] + d1[u] - (n - 1)
        c2 = d0[u] - d1[u] + (n - 1)
        assert r2 % 2 == 0 and c2 % 2 == 0
        r = r2 // 2
        c = c2 // 2
        assert 0 <= r < n and 0 <= c < n
        assert grid[r][c] is None
        grid[r][c] = u

    return [[cell for cell in row if cell is not None] for row in grid]


def solve_part1(text: str) -> str:
    adj = parse_input(text)
    grid = reconstruct_grid(adj)
    n = len(grid)
    assert n % 2 == 1, f"Expected odd grid size for unique center, got {n}"
    return grid[n // 2][n // 2]


def solve_part2(
    text: str,
    anchors: dict[str, tuple[int, int]],
    target_id: str,
) -> str:
    adj = parse_input(text)
    grid = reconstruct_grid(adj)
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

    dr2, dc2 = r2 - r1, c2 - c1
    dr3, dc3 = r3 - r1, c3 - c1

    dx2, dy2 = x2 - x1, y2 - y1
    dx3, dy3 = x3 - x1, y3 - y1

    det = dr2 * dc3 - dc2 * dr3
    assert det != 0, "Collinear anchors"

    # [dr2 dc2] [ux vx] = [dx2 dy2]
    # [dr3 dc3] [uy vy]   [dx3 dy3]
    ux_num = dc3 * dx2 - dc2 * dx3
    vx_num = -dr3 * dx2 + dr2 * dx3
    uy_num = dc3 * dy2 - dc2 * dy3
    vy_num = -dr3 * dy2 + dr2 * dy3

    assert ux_num % det == 0 and vx_num % det == 0
    assert uy_num % det == 0 and vy_num % det == 0

    ux, vx = ux_num // det, vx_num // det
    uy, vy = uy_num // det, vy_num // det

    # Verify orthogonality and equal step length
    assert ux * vx + uy * vy == 0
    assert ux * ux + uy * uy == vx * vx + vy * vy

    rt, ct = pos[target_id]
    drt, dct = rt - r1, ct - c1
    xt = x1 + drt * ux + dct * vx
    yt = y1 + drt * uy + dct * vy
    return f"{xt},{yt}"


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
    assert solve_part1(EXAMPLE) == "6"
    assert (
        solve_part2(
            EXAMPLE,
            {"1": (11, 20), "2": (10, 22), "3": (12, 20)},
            "7",
        )
        == "12,22"
    )
    input_path = Path("inputs/day06/puzzle_input.txt")
    text = input_path.read_text()
    print(f"Part 1: {solve_part1(text)}")
    p2 = solve_part2(
        text,
        {"1": (47, 30), "2": (29, 59), "3": (56, 35)},
        "2026",
    )
    print(f"Part 2: {p2}")


if __name__ == "__main__":
    main()
