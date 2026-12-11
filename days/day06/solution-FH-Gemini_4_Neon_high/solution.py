from collections import Counter, defaultdict, deque
from fractions import Fraction
from pathlib import Path
import math


def parse_graph(text: str) -> dict[int, set[int]]:
    adj: dict[int, set[int]] = defaultdict(set)
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        left, right = line.split("-")
        u = int(left)
        for part in right.split(","):
            v = int(part)
            adj[u].add(v)
            adj[v].add(u)
    return dict(adj)


def reconstruct_grid(adj: dict[int, set[int]]) -> list[list[int]]:
    num_nodes = len(adj)
    n = math.isqrt(num_nodes)
    assert n * n == num_nodes, f"Not a square number of nodes: {num_nodes}"

    deg_counts = Counter(len(nbrs) for nbrs in adj.values())
    if n == 1:
        node = next(iter(adj))
        return [[node]]

    assert deg_counts[2] == 4, f"Expected 4 corners, got {deg_counts}"
    assert deg_counts[3] == 4 * (n - 2), f"Expected {4 * (n - 2)} edge nodes, got {deg_counts}"
    assert deg_counts[4] == (n - 2) ** 2, f"Expected {(n - 2) ** 2} interior nodes, got {deg_counts}"
    assert set(deg_counts.keys()) <= {2, 3, 4}, f"Unexpected degrees: {deg_counts}"

    corners = sorted(u for u, nbrs in adj.items() if len(nbrs) == 2)
    start = corners[0]
    n1, n2 = sorted(adj[start])

    grid = [[-1] * n for _ in range(n)]
    used: set[int] = set()

    def place(r: int, c: int, node: int) -> None:
        assert node not in used, f"Node {node} already placed"
        grid[r][c] = node
        used.add(node)

    place(0, 0, start)
    place(0, 1, n1)
    place(1, 0, n2)

    # Fill rest of row 0 along the border (degree <= 3)
    for c in range(2, n):
        prev = grid[0][c - 1]
        candidates = [v for v in adj[prev] if v not in used and len(adj[v]) <= 3]
        assert len(candidates) == 1, f"Row 0 col {c}: candidates={candidates}"
        place(0, c, candidates[0])

    # Fill remaining rows
    for r in range(1, n):
        if r >= 2:
            above = grid[r - 1][0]
            candidates = [v for v in adj[above] if v not in used]
            assert len(candidates) == 1, f"Row {r} col 0: candidates={candidates}"
            place(r, 0, candidates[0])
        for c in range(1, n):
            above = grid[r - 1][c]
            left = grid[r][c - 1]
            candidates = [v for v in (adj[above] & adj[left]) if v not in used]
            assert len(candidates) == 1, f"Row {r} col {c}: candidates={candidates}"
            place(r, c, candidates[0])

    assert len(used) == num_nodes

    # Verify exact edge match
    for r in range(n):
        for c in range(n):
            u = grid[r][c]
            expected = set()
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n:
                    expected.add(grid[nr][nc])
            assert adj[u] == expected, f"Mismatch at ({r},{c}) node {u}: {adj[u]} != {expected}"

    return grid


def solve_part1(text: str) -> int:
    adj = parse_graph(text)
    grid = reconstruct_grid(adj)
    n = len(grid)
    assert n % 2 == 1, f"Grid size {n} is not odd, no exact middle"
    mid = n // 2
    center = grid[mid][mid]

    # Independent cross-check via BFS from border nodes
    border = [u for u, nbrs in adj.items() if len(nbrs) < 4]
    dist = {u: 0 for u in border}
    q = deque(border)
    while q:
        u = q.popleft()
        for v in adj[u]:
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    max_d = max(dist.values())
    farthest = [u for u, d in dist.items() if d == max_d]
    assert farthest == [center], f"BFS cross-check mismatch: {farthest} vs {center}"
    assert max_d == mid

    return center


def solve_part2(
    text: str,
    anchors: dict[int, tuple[int, int]],
    target_id: int,
) -> str:
    adj = parse_graph(text)
    grid = reconstruct_grid(adj)
    pos = {
        node: (r, c)
        for r, row in enumerate(grid)
        for c, node in enumerate(row)
    }

    ids = sorted(anchors.keys())
    assert len(ids) == 3
    p1, p2, p3 = (pos[i] for i in ids)
    q1, q2, q3 = (anchors[i] for i in ids)

    # Solve unique affine map T(r, c) = A * [r, c]^T + b using exact rational arithmetic
    # [dr1 dr2] -> [dx1 dx2]
    # [dc1 dc2]    [dy1 dy2]
    dr1, dc1 = p2[0] - p1[0], p2[1] - p1[1]
    dr2, dc2 = p3[0] - p1[0], p3[1] - p1[1]
    det = dr1 * dc2 - dr2 * dc1
    assert det != 0, "Anchor lights are collinear"

    dx1, dy1 = q2[0] - q1[0], q2[1] - q1[1]
    dx2, dy2 = q3[0] - q1[0], q3[1] - q1[1]

    # A = [[dx1, dx2], [dy1, dy2]] * [[dc2, -dr2], [-dc1, dr1]] / det
    a00 = Fraction(dx1 * dc2 - dx2 * dc1, det)
    a01 = Fraction(-dx1 * dr2 + dx2 * dr1, det)
    a10 = Fraction(dy1 * dc2 - dy2 * dc1, det)
    a11 = Fraction(-dy1 * dr2 + dy2 * dr1, det)

    # Verify A is a similarity transformation (squares remain squares): A^T A = s^2 * I
    col0_sq = a00 * a00 + a10 * a10
    col1_sq = a01 * a01 + a11 * a11
    dot01 = a00 * a01 + a10 * a11
    assert col0_sq == col1_sq and dot01 == 0, f"Not a similarity transform: A={((a00, a01), (a10, a11))}"

    bx = q1[0] - (a00 * p1[0] + a01 * p1[1])
    by = q1[1] - (a10 * p1[0] + a11 * p1[1])

    def transform(r: int, c: int) -> tuple[Fraction, Fraction]:
        return (a00 * r + a01 * c + bx, a10 * r + a11 * c + by)

    # Verify all 3 anchors map exactly
    for i in ids:
        assert transform(*pos[i]) == anchors[i]

    # Also cross-check against the 8 dihedral grid orientations + integer translation
    dihedral_matches = []
    for orient in (
        lambda r, c: (r, c),
        lambda r, c: (r, -c),
        lambda r, c: (-r, c),
        lambda r, c: (-r, -c),
        lambda r, c: (c, r),
        lambda r, c: (c, -r),
        lambda r, c: (-c, r),
        lambda r, c: (-c, -r),
    ):
        ox1, oy1 = orient(*p1)
        tx, ty = q1[0] - ox1, q1[1] - oy1
        if all(
            (orient(*pos[i])[0] + tx, orient(*pos[i])[1] + ty) == anchors[i]
            for i in ids
        ):
            tr, tc = pos[target_id]
            ox, oy = orient(tr, tc)
            dihedral_matches.append((ox + tx, oy + ty))

    tx, ty = transform(*pos[target_id])
    assert tx.denominator == 1 and ty.denominator == 1, f"Non-integer coords: {(tx, ty)}"
    result = (int(tx), int(ty))

    if dihedral_matches:
        assert dihedral_matches == [result], f"Dihedral cross-check mismatch: {dihedral_matches} vs {result}"

    return f"{result[0]},{result[1]}"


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
    ex_ans1 = solve_part1(EXAMPLE)
    assert ex_ans1 == 6, f"Example Part 1 failed: got {ex_ans1}, expected 6"
    print(f"Example Part 1: {ex_ans1}")

    ex_ans2 = solve_part2(
        EXAMPLE,
        anchors={1: (11, 20), 2: (10, 22), 3: (12, 20)},
        target_id=7,
    )
    assert ex_ans2 == "12,22", f"Example Part 2 failed: got {ex_ans2}, expected 12,22"
    print(f"Example Part 2: {ex_ans2}")

    input_path = Path("inputs/day06/puzzle_input.txt")
    text = input_path.read_text()

    ans1 = solve_part1(text)
    print(f"Part 1: {ans1}")

    ans2 = solve_part2(
        text,
        anchors={1: (47, 30), 2: (29, 59), 3: (56, 35)},
        target_id=2026,
    )
    print(f"Part 2: {ans2}")


if __name__ == "__main__":
    main()
