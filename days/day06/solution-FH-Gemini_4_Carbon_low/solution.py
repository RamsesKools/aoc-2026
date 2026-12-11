from collections import defaultdict
import math
from pathlib import Path


def parse_graph(text: str) -> dict[str, set[str]]:
    adj: dict[str, set[str]] = defaultdict(set)
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        left, right = line.split("-")
        u = left.strip()
        for v in right.split(","):
            v = v.strip()
            if v:
                adj[u].add(v)
                adj[v].add(u)
    return dict(adj)


def reconstruct_grid(adj: dict[str, set[str]]) -> list[list[str]]:
    total = len(adj)
    n = math.isqrt(total)
    assert n * n == total, f"Total nodes {total} is not a perfect square"

    if n == 1:
        return [[next(iter(adj))]]

    corners = sorted(u for u, nbrs in adj.items() if len(nbrs) == 2)
    assert len(corners) == 4, f"Expected 4 corners, got {len(corners)}"

    grid: list[list[str | None]] = [[None] * n for _ in range(n)]
    placed: set[str] = set()

    c0 = corners[0]
    n_list = sorted(adj[c0])
    grid[0][0] = c0
    grid[0][1] = n_list[0]
    grid[1][0] = n_list[1]
    placed.update([c0, n_list[0], n_list[1]])

    for c in range(2, n):
        prev = grid[0][c - 1]
        assert prev is not None
        candidates = [
            v for v in adj[prev]
            if v not in placed and len(adj[v]) in (2, 3)
        ]
        assert len(candidates) == 1, f"Row 0 col {c} candidates: {candidates}"
        grid[0][c] = candidates[0]
        placed.add(candidates[0])

    for r in range(1, n):
        for c in range(n):
            if grid[r][c] is not None:
                continue
            above = grid[r - 1][c]
            assert above is not None
            candidates = [v for v in adj[above] if v not in placed]
            assert len(candidates) == 1, f"Row {r} col {c} candidates: {candidates}"
            grid[r][c] = candidates[0]
            placed.add(candidates[0])

    assert len(placed) == total
    final_grid: list[list[str]] = [[cell for cell in row if cell is not None] for row in grid]
    for r in range(n):
        for c in range(n):
            u = final_grid[r][c]
            expected_nbrs = set()
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n:
                    expected_nbrs.add(final_grid[nr][nc])
            assert adj[u] == expected_nbrs, f"Mismatch at ({r}, {c}) node {u}"

    return final_grid


def solve_part1(grid: list[list[str]]) -> str:
    n = len(grid)
    assert n % 2 == 1, f"Grid size {n} is even, middle is ambiguous!"
    return grid[n // 2][n // 2]


def solve_part2(
    grid: list[list[str]],
    anchors: dict[str, tuple[int, int]],
    target_id: str,
) -> str:
    pos = {
        grid[r][c]: (r, c)
        for r in range(len(grid))
        for c in range(len(grid[r]))
    }

    anchor_items = list(anchors.items())
    first_id, (tx0, ty0) = anchor_items[0]
    r0, c0 = pos[first_id]

    # General 2D orthogonal similarity / Euclidean isometry on Z^2:
    # A unit step (1, 0) in grid maps to (ux, uy), and (0, 1) maps to either (-uy, ux) or (uy, -ux),
    # with |(ux, uy)| > 0. With 3 non-collinear anchors, any 2D similarity is uniquely determined.
    matches: list[tuple[int, int]] = []
    second_id, (tx1, ty1) = anchor_items[1]
    dr1 = pos[second_id][0] - r0
    dc1 = pos[second_id][1] - c0
    dx1 = tx1 - tx0
    dy1 = ty1 - ty0
    denom = dr1 * dr1 + dc1 * dc1
    assert denom > 0

    for reflect in (1, -1):
        # X - tx0 = dr * ux + reflect * dc * (-uy)
        # Y - ty0 = dr * uy + reflect * dc * (ux)
        # Solve linear system for (ux, uy):
        # dr1 * ux - reflect * dc1 * uy = dx1
        # reflect * dc1 * ux + dr1 * uy = dy1
        num_ux = dx1 * dr1 + dy1 * reflect * dc1
        num_uy = dy1 * dr1 - dx1 * reflect * dc1
        if num_ux % denom != 0 or num_uy % denom != 0:
            continue
        ux = num_ux // denom
        uy = num_uy // denom
        if ux == 0 and uy == 0:
            continue

        def transform(r: int, c: int, ux: int = ux, uy: int = uy, ref: int = reflect) -> tuple[int, int]:
            dr = r - r0
            dc = c - c0
            x = tx0 + dr * ux - ref * dc * uy
            y = ty0 + dr * uy + ref * dc * ux
            return (x, y)

        if all(transform(*pos[aid]) == target for aid, target in anchor_items):
            matches.append(transform(*pos[target_id]))

    assert len(matches) == 1, f"Expected unique orientation match, got {matches}"
    ans_x, ans_y = matches[0]
    return f"{ans_x},{ans_y}"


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
    ex_grid = reconstruct_grid(parse_graph(EXAMPLE))
    assert solve_part1(ex_grid) == "6"
    ex_p2 = solve_part2(
        ex_grid,
        {"1": (11, 20), "2": (10, 22), "3": (12, 20)},
        "7",
    )
    assert ex_p2 == "12,22", f"Example Part 2 failed: got {ex_p2}"

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day06" / "puzzle_input.txt"
    text = input_path.read_text()
    grid = reconstruct_grid(parse_graph(text))

    p1 = solve_part1(grid)
    p2 = solve_part2(
        grid,
        {"1": (47, 30), "2": (29, 59), "3": (56, 35)},
        "2026",
    )
    print(f"Part 1: {p1}")
    print(f"Part 2: {p2}")


if __name__ == "__main__":
    main()
