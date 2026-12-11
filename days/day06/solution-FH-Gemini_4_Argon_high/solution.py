from collections import defaultdict
from pathlib import Path

EXAMPLE = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3"""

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
    return adj

def build_grid(adj: dict[int, set[int]]) -> list[list[int]]:
    num_nodes = len(adj)
    n = int(round(num_nodes ** 0.5))
    assert n * n == num_nodes, f"Not a square grid: {num_nodes} nodes"

    corners = [u for u, nbrs in adj.items() if len(nbrs) == 2]
    assert len(corners) == 4, f"Expected 4 corners, got {len(corners)}"

    start = min(corners)
    start_nbrs = sorted(adj[start])
    row0 = [start, start_nbrs[0]]
    visited = set(row0)
    while len(row0) < n:
        curr = row0[-1]
        next_candidates = [
            v for v in adj[curr]
            if v not in visited and len(adj[v]) <= 3
        ]
        assert len(next_candidates) == 1, f"Expected 1 boundary candidate, got {next_candidates}"
        nxt = next_candidates[0]
        row0.append(nxt)
        visited.add(nxt)

    grid = [row0]
    for r in range(1, n):
        row = []
        for c in range(n):
            above = grid[r - 1][c]
            unvisited = [v for v in adj[above] if v not in visited]
            assert len(unvisited) == 1, f"At ({r},{c}), expected 1 unvisited neighbor of {above}, got {unvisited}"
            nxt = unvisited[0]
            row.append(nxt)
            visited.add(nxt)
        grid.append(row)

    for r in range(n):
        for c in range(n):
            expected = set()
            if r > 0:
                expected.add(grid[r - 1][c])
            if r + 1 < n:
                expected.add(grid[r + 1][c])
            if c > 0:
                expected.add(grid[r][c - 1])
            if c + 1 < n:
                expected.add(grid[r][c + 1])
            assert adj[grid[r][c]] == expected, f"Mismatch at ({r},{c})"

    return grid

def solve_part1(grid: list[list[int]]) -> int:
    n = len(grid)
    assert n % 2 == 1, f"Expected odd grid size, got {n}"
    return grid[n // 2][n // 2]

def solve_part2(
    grid: list[list[int]],
    known_points: dict[int, tuple[int, int]],
    target_id: int,
) -> str:
    pos: dict[int, tuple[int, int]] = {}
    for r, row in enumerate(grid):
        for c, val in enumerate(row):
            pos[val] = (r, c)

    # Try all 8 dihedral orientations of the grid:
    # An orientation maps (r, c) -> (x0 + a*r + b*c, y0 + d*r + e*c)
    # where (a, b) and (d, e) are orthogonal unit vectors in {(-1,0), (1,0), (0,-1), (0,1)}
    unit_vecs = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    valid_transforms = []
    p1_id = next(iter(known_points))
    r1, c1 = pos[p1_id]
    x1, y1 = known_points[p1_id]

    for a, b in unit_vecs:
        for d, e in unit_vecs:
            if a * d + b * e != 0:
                continue
            # x(r, c) = x1 + a*(r - r1) + b*(c - c1)
            # y(r, c) = y1 + d*(r - r1) + e*(c - c1)
            ok = True
            for lid, (kx, ky) in known_points.items():
                lr, lc = pos[lid]
                tx = x1 + a * (lr - r1) + b * (lc - c1)
                ty = y1 + d * (lr - r1) + e * (lc - c1)
                if (tx, ty) != (kx, ky):
                    ok = False
                    break
            if ok:
                valid_transforms.append((a, b, d, e))

    assert len(valid_transforms) == 1, f"Expected 1 valid transform, got {valid_transforms}"
    a, b, d, e = valid_transforms[0]
    tr, tc = pos[target_id]
    ans_x = x1 + a * (tr - r1) + b * (tc - c1)
    ans_y = y1 + d * (tr - r1) + e * (tc - c1)
    return f"{ans_x},{ans_y}"

if __name__ == "__main__":
    ex_grid = build_grid(parse_graph(EXAMPLE))
    ex_ans1 = solve_part1(ex_grid)
    print(f"Example Part 1: {ex_ans1} (expected 6)")
    assert ex_ans1 == 6

    ex_ans2 = solve_part2(
        ex_grid,
        {1: (11, 20), 2: (10, 22), 3: (12, 20)},
        7,
    )
    print(f"Example Part 2: {ex_ans2} (expected 12,22)")
    assert ex_ans2 == "12,22"

    input_path = Path("inputs/day06/puzzle_input.txt")
    puzzle_grid = build_grid(parse_graph(input_path.read_text()))
    print(f"Grid size: {len(puzzle_grid)}x{len(puzzle_grid)}")
    ans1 = solve_part1(puzzle_grid)
    print(f"Part 1 Answer: {ans1}")

    ans2 = solve_part2(
        puzzle_grid,
        {1: (47, 30), 2: (29, 59), 3: (56, 35)},
        2026,
    )
    print(f"Part 2 Answer: {ans2}")
