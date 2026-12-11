from collections import defaultdict
from pathlib import Path
import math


EXAMPLE = """\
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
    num_nodes = len(adj)
    n = math.isqrt(num_nodes)
    assert n * n == num_nodes, f"Expected square grid, got {num_nodes} nodes"

    corners = [u for u, nbrs in adj.items() if len(nbrs) == 2]
    assert len(corners) == 4, f"Expected 4 corners, got {len(corners)}"

    grid = [[0] * n for _ in range(n)]
    placed: set[int] = set()

    # Place (0, 0)
    c0 = sorted(corners)[0]
    grid[0][0] = c0
    placed.add(c0)

    # Pick one neighbor of (0, 0) as (0, 1)
    first_nbrs = sorted(adj[c0])
    grid[0][1] = first_nbrs[0]
    placed.add(grid[0][1])

    # Fill the rest of row 0
    for col in range(1, n - 1):
        curr = grid[0][col]
        candidates = [v for v in adj[curr] if v not in placed and len(adj[v]) <= 3]
        assert len(candidates) == 1, f"Row 0 col {col}: expected 1 boundary candidate, got {candidates}"
        nxt = candidates[0]
        grid[0][col + 1] = nxt
        placed.add(nxt)

    # Fill remaining rows 1..n-1
    for row in range(1, n):
        for col in range(n):
            above = grid[row - 1][col]
            candidates = [v for v in adj[above] if v not in placed]
            assert len(candidates) == 1, f"Row {row} col {col}: expected 1 candidate below {above}, got {candidates}"
            nxt = candidates[0]
            grid[row][col] = nxt
            placed.add(nxt)

    assert len(placed) == num_nodes
    # Verify all grid edges match adj
    for r in range(n):
        for c in range(n):
            expected_nbrs = set()
            if r > 0:
                expected_nbrs.add(grid[r - 1][c])
            if r + 1 < n:
                expected_nbrs.add(grid[r + 1][c])
            if c > 0:
                expected_nbrs.add(grid[r][c - 1])
            if c + 1 < n:
                expected_nbrs.add(grid[r][c + 1])
            assert adj[grid[r][c]] == expected_nbrs

    return grid


def solve_part1(text: str) -> int:
    adj = parse_graph(text)
    grid = reconstruct_grid(adj)
    n = len(grid)
    assert n % 2 == 1, f"Expected odd grid size for unique center, got {n}"
    mid = n // 2
    return grid[mid][mid]


def solve_part2(
    text: str,
    anchors: dict[int, tuple[int, int]],
    target_id: int,
) -> str:
    adj = parse_graph(text)
    grid = reconstruct_grid(adj)
    n = len(grid)
    pos: dict[int, tuple[int, int]] = {}
    for r in range(n):
        for c in range(n):
            pos[grid[r][c]] = (r, c)

    r1, c1 = pos[1]
    x1, y1 = anchors[1]

    # Try all 8 axis-aligned grid symmetries (sign_r, sign_c, swap_rc)
    matches = []
    for swap in (False, True):
        for sr in (-1, 1):
            for sc in (-1, 1):
                def transform(r: int, c: int) -> tuple[int, int]:
                    dr = (r - r1) * sr
                    dc = (c - c1) * sc
                    if swap:
                        dr, dc = dc, dr
                    return (x1 + dr, y1 + dc)

                ok = True
                for aid, (ax, ay) in anchors.items():
                    ar, ac = pos[aid]
                    if transform(ar, ac) != (ax, ay):
                        ok = False
                        break
                if ok:
                    tr, tc = pos[target_id]
                    tx, ty = transform(tr, tc)
                    matches.append((swap, sr, sc, tx, ty))

    assert len(matches) == 1, f"Expected 1 valid orientation, got {matches}"
    _, _, _, tx, ty = matches[0]
    return f"{tx},{ty}"


if __name__ == "__main__":
    example_ans = solve_part1(EXAMPLE)
    assert example_ans == 6, f"Expected 6, got {example_ans}"
    print(f"Example Part 1: {example_ans}")

    example_p2 = solve_part2(
        EXAMPLE,
        {1: (11, 20), 2: (10, 22), 3: (12, 20)},
        target_id=7,
    )
    assert example_p2 == "12,22", f"Expected 12,22, got {example_p2}"
    print(f"Example Part 2: {example_p2}")

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day06" / "puzzle_input.txt"
    puzzle_text = input_path.read_text()
    part1_ans = solve_part1(puzzle_text)
    print(f"Part 1: {part1_ans}")

    part2_ans = solve_part2(
        puzzle_text,
        {1: (47, 30), 2: (29, 59), 3: (56, 35)},
        target_id=2026,
    )
    print(f"Part 2: {part2_ans}")
