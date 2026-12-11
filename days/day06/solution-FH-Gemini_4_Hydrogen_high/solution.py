from collections import defaultdict
import math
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
    return dict(adj)


def reconstruct_grid(adj: dict[int, set[int]]) -> list[list[int]]:
    total = len(adj)
    n = math.isqrt(total)
    assert n * n == total, f"Node count {total} is not a square"

    corners = [u for u, nbrs in adj.items() if len(nbrs) == 2]
    assert len(corners) == 4, f"Expected 4 corners, got {len(corners)}"

    if n == 1:
        return [[corners[0]]]

    grid = [[-1] * n for _ in range(n)]
    placed = set()

    c0 = corners[0]
    grid[0][0] = c0
    placed.add(c0)

    n0, n1 = sorted(adj[c0])
    grid[0][1] = n0
    grid[1][0] = n1
    placed.add(n0)
    placed.add(n1)

    for c in range(2, n):
        prev = grid[0][c - 1]
        candidates = [
            v for v in adj[prev]
            if v not in placed and len(adj[v]) in (2, 3)
        ]
        assert len(candidates) == 1, f"Ambiguous top row at col {c}: {candidates}"
        nxt = candidates[0]
        grid[0][c] = nxt
        placed.add(nxt)

    for r in range(2, n):
        prev = grid[r - 1][0]
        candidates = [
            v for v in adj[prev]
            if v not in placed and len(adj[v]) in (2, 3)
        ]
        assert len(candidates) == 1, f"Ambiguous left col at row {r}: {candidates}"
        nxt = candidates[0]
        grid[r][0] = nxt
        placed.add(nxt)

    for r in range(1, n):
        for c in range(1, n):
            up = grid[r - 1][c]
            left = grid[r][c - 1]
            candidates = [
                v for v in (adj[up] & adj[left])
                if v not in placed
            ]
            assert len(candidates) == 1, f"Ambiguous cell ({r}, {c}): {candidates}"
            nxt = candidates[0]
            grid[r][c] = nxt
            placed.add(nxt)

    edge_count_adj = sum(len(nbrs) for nbrs in adj.values()) // 2
    expected_edges = 2 * n * (n - 1)
    assert edge_count_adj == expected_edges, f"Edge mismatch: {edge_count_adj} != {expected_edges}"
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
            assert adj[u] == expected_nbrs, f"Neighbor mismatch at ({r}, {c})"

    return grid


def solve_part1(text: str) -> int:
    adj = parse_input(text)
    grid = reconstruct_grid(adj)
    n = len(grid)
    assert n % 2 == 1, f"Grid size {n} is not odd"
    mid = n // 2
    return grid[mid][mid]


def d4_transforms():
    # All 8 orthogonal transforms of (r, c) -> (x, y)
    yield lambda r, c: (r, c)
    yield lambda r, c: (r, -c)
    yield lambda r, c: (-r, c)
    yield lambda r, c: (-r, -c)
    yield lambda r, c: (c, r)
    yield lambda r, c: (c, -r)
    yield lambda r, c: (-c, r)
    yield lambda r, c: (-c, -r)


def solve_part2(text: str, anchors: dict[int, tuple[int, int]], target_id: int) -> tuple[int, int]:
    adj = parse_input(text)
    grid = reconstruct_grid(adj)
    n = len(grid)
    pos = {grid[r][c]: (r, c) for r in range(n) for c in range(n)}

    matches = []
    anchor_items = list(anchors.items())
    id0, target0 = anchor_items[0]
    r0, c0 = pos[id0]

    for tf in d4_transforms():
        x0, y0 = tf(r0, c0)
        dx = target0[0] - x0
        dy = target0[1] - y0
        if all(
            (tf(*pos[lid])[0] + dx, tf(*pos[lid])[1] + dy) == tcoord
            for lid, tcoord in anchor_items
        ):
            tr, tc = pos[target_id]
            tx, ty = tf(tr, tc)
            matches.append((tx + dx, ty + dy))

    assert len(matches) == 1, f"Expected unique orientation match, got {matches}"
    return matches[0]


def main() -> None:
    example = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3"""
    ex_ans1 = solve_part1(example)
    assert ex_ans1 == 6, f"Expected 6, got {ex_ans1}"
    print(f"Example Part 1: {ex_ans1}")

    ex_ans2 = solve_part2(example, {1: (11, 20), 2: (10, 22), 3: (12, 20)}, 7)
    assert ex_ans2 == (12, 22), f"Expected (12, 22), got {ex_ans2}"
    print(f"Example Part 2: {ex_ans2[0]},{ex_ans2[1]}")

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day06" / "puzzle_input.txt"
    text = input_path.read_text()
    ans1 = solve_part1(text)
    print(f"Part 1: {ans1}")

    ans2 = solve_part2(text, {1: (47, 30), 2: (29, 59), 3: (56, 35)}, 2026)
    print(f"Part 2: {ans2[0]},{ans2[1]}")


if __name__ == "__main__":
    main()
